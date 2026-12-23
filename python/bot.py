"""A WhatsApp / Telegram / MAX reply bot on the TehProf Dialogs Gateway API. Python 3.10+, standard library only.

    export DIALOGS_KEY=gw_...          # Settings -> API in TehProf Dialogs
    export DIALOGS_SECRET=...          # hmac_secret returned by PUT /webhook/
    python bot.py                      # listens on port 8080; put https in front of it
"""
import hashlib
import hmac
import json
import os
import time
import urllib.request
from collections import OrderedDict
from concurrent.futures import ThreadPoolExecutor
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from threading import Lock

API = os.environ.get("DIALOGS_API", "https://dialogs.tehprof.kz/api/v1/gw")
KEY = os.environ.get("DIALOGS_KEY", "")
SECRET = os.environ.get("DIALOGS_SECRET", "")
pool = ThreadPoolExecutor(8)


def answer(message: dict) -> str:
    """Your logic goes here: a rule, a database lookup or a call to an AI model. Return "" to stay silent."""
    return f"Thank you! We received: {message['text'][:200]}"


def verify(raw: bytes, headers, secret: str) -> bool:
    """The signature covers the raw bytes, so check it before parsing JSON."""
    ts, delivery = headers.get("X-Dialogs-Timestamp", ""), headers.get("X-Dialogs-Delivery-ID", "")
    if not secret or not ts.isascii() or not ts.isdigit() or abs(time.time() - int(ts)) > 300:
        return False
    want = "sha256=" + hmac.new(secret.encode(), f"{ts}.{delivery}.".encode() + raw, hashlib.sha256).hexdigest()
    # Two comma-separated values arrive while a secret is being rotated.
    sent = headers.get("X-Dialogs-Signature-V2", "").split(",")
    return any(hmac.compare_digest(want.encode(), s.strip().encode()) for s in sent)


def should_answer(m: dict) -> bool:
    """Only a new text from a customer: never our own replies, service notices or group chats."""
    group = m.get("chat_type") == "whatsapp" and m.get("sender_phone") not in ("", None, m.get("chat_id"))
    return (
        m.get("event") == "message.created"
        and m.get("direction") == "incoming"
        and m.get("source") == "customer"
        and bool(m.get("text"))
        and not (m.get("metadata") or {}).get("notice")
        and not group
    )


def send(m: dict, text: str) -> dict:
    body = {
        "channel_id": m["channel_id"],
        "chat_type": m["chat_type"],
        "chat_id": m["chat_id"],
        "client_msg_id": f"bot-{m['message_id']}",  # a repeat with the same id is not delivered twice
        "text": text,
    }
    request = urllib.request.Request(
        f"{API}/messages/",
        json.dumps(body).encode(),
        {"Authorization": f"Bearer {KEY}", "Content-Type": "application/json"},
    )
    with urllib.request.urlopen(request, timeout=30) as response:
        return json.load(response)  # {"message_id": ...}: accepted, not delivered yet


def handle(m: dict) -> None:
    try:
        text = answer(m)
        if text:
            print("accepted", send(m, text)["message_id"])
    except Exception as error:  # one failed answer must not stop the bot
        detail = error.read().decode(errors="replace")[:300] if hasattr(error, "read") else ""
        print("not sent:", error, detail)


class Seen:
    """Deliveries already accepted. In memory: use a database or Redis if you run several copies."""

    def __init__(self, size: int = 10_000):
        self.ids, self.size, self.lock = OrderedDict(), size, Lock()

    def add(self, delivery: str) -> bool:
        with self.lock:
            if delivery in self.ids:
                return False
            self.ids[delivery] = True
            if len(self.ids) > self.size:
                self.ids.popitem(last=False)
            return True


seen = Seen()


class Webhook(BaseHTTPRequestHandler):
    def do_POST(self):
        length = int(self.headers.get("Content-Length") or 0)
        if not 0 < length <= 5_000_000:
            return self.reply(400)
        raw = self.rfile.read(length)
        if not verify(raw, self.headers, SECRET):
            return self.reply(401)
        payload = json.loads(raw)
        new = seen.add(self.headers["X-Dialogs-Delivery-ID"])
        self.reply(200)  # answer within 10 seconds, do the work afterwards
        if new:
            for m in payload.get("messages", []):
                if should_answer(m):
                    pool.submit(handle, m)
            for s in payload.get("statuses", []):
                if s["status"] == "failed":
                    print("failed", s["message_id"], s.get("error"))

    def reply(self, code: int) -> None:
        self.send_response(code)
        self.send_header("Content-Length", "0")
        self.end_headers()

    def log_message(self, *args):
        pass


if __name__ == "__main__":
    if not (KEY and SECRET):
        raise SystemExit("Set DIALOGS_KEY and DIALOGS_SECRET first")
    ThreadingHTTPServer(("", int(os.environ.get("PORT", 8080))), Webhook).serve_forever()
