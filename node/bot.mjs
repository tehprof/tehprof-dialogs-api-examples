// A WhatsApp / Telegram / MAX reply bot on the TehProf Dialogs Gateway API. Node 18+, no packages.
//   DIALOGS_KEY=gw_... DIALOGS_SECRET=... node bot.mjs      listens on port 8080; put https in front of it
import { createHmac, timingSafeEqual } from "node:crypto";
import { createServer } from "node:http";

const { DIALOGS_KEY: KEY, DIALOGS_SECRET: SECRET, PORT = 8080 } = process.env;
const API = process.env.DIALOGS_API ?? "https://dialogs.tehprof.kz/api/v1/gw";

// Your logic goes here: a rule, a database lookup or a call to an AI model. Return "" to stay silent.
async function answer(message) {
  return `Thank you! We received: ${message.text.slice(0, 200)}`;
}

// The signature covers the raw bytes, so check it before parsing JSON.
function verify(raw, headers, secret) {
  const ts = headers["x-dialogs-timestamp"];
  if (!(Math.abs(Date.now() / 1000 - Number(ts)) <= 300)) return false;
  const want = Buffer.from(
    "sha256=" + createHmac("sha256", secret).update(`${ts}.${headers["x-dialogs-delivery-id"]}.`).update(raw).digest("hex"),
  );
  // Two comma-separated values arrive while a secret is being rotated.
  return (headers["x-dialogs-signature-v2"] ?? "").split(",").some((s) => {
    const got = Buffer.from(s.trim());
    return got.length === want.length && timingSafeEqual(got, want);
  });
}

// Only a new text from a customer: never our own replies, service notices or group chats.
const shouldAnswer = (m) =>
  m.event === "message.created" && m.direction === "incoming" && m.source === "customer" && Boolean(m.text) &&
  !m.metadata?.notice && !(m.chat_type === "whatsapp" && m.sender_phone && m.sender_phone !== m.chat_id);

async function handle(m) {
  try {
    const text = await answer(m);
    if (!text) return;
    const response = await fetch(`${API}/messages/`, {
      method: "POST",
      headers: { Authorization: `Bearer ${KEY}`, "Content-Type": "application/json" },
      body: JSON.stringify({
        channel_id: m.channel_id,
        chat_type: m.chat_type,
        chat_id: m.chat_id,
        client_msg_id: `bot-${m.message_id}`, // a repeat with the same id is not delivered twice
        text,
      }),
    });
    const result = await response.json();
    // 201 means accepted, not delivered: the outcome arrives later in "statuses".
    console.log(response.ok ? "accepted" : "not sent:", response.ok ? result.message_id : result);
  } catch (error) {
    console.error("not sent:", error.message);
  }
}

const seen = new Set(); // in memory: use a database or Redis if you run several copies

if (!KEY || !SECRET) throw new Error("Set DIALOGS_KEY and DIALOGS_SECRET first");
createServer(async (request, response) => {
  const chunks = [];
  for await (const chunk of request) chunks.push(chunk);
  const raw = Buffer.concat(chunks);
  if (request.method !== "POST" || !verify(raw, request.headers, SECRET)) return response.writeHead(401).end();
  response.writeHead(200).end(); // answer within 10 seconds, do the work afterwards
  const delivery = request.headers["x-dialogs-delivery-id"];
  if (seen.has(delivery)) return;
  seen.add(delivery);
  if (seen.size > 10_000) seen.delete(seen.values().next().value);
  const { messages = [], statuses = [] } = JSON.parse(raw);
  for (const m of messages) if (shouldAnswer(m)) handle(m);
  for (const s of statuses) if (s.status === "failed") console.log("failed", s.message_id, s.error);
}).listen(PORT);
