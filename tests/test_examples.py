"""Runs both bots against a stand-in for the Gateway API. No key needed: python3 tests/test_examples.py"""
import hashlib
import hmac
import json
import os
import subprocess
import sys
import threading
import time
import unittest
import urllib.error
import urllib.request
import uuid
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SECRET = "test-secret"
sent = []


class Gateway(BaseHTTPRequestHandler):
    def do_POST(self):
        body = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
        ok = self.headers["Authorization"] == "Bearer gw_test" and self.path == "/messages/"
        sent.append(body)
        out = json.dumps({"message_id": "msg_1"} if ok else {"error": "unauthorized"}).encode()
        self.send_response(201 if ok else 401)
        self.send_header("Content-Length", str(len(out)))
        self.end_headers()
        self.wfile.write(out)

    def log_message(self, *args):
        pass


def message(**change):
    return {
        "event": "message.created", "message_id": "8841", "channel_id": "32", "chat_type": "whatsapp",
        "chat_id": "77010009988", "direction": "incoming", "source": "customer", "text": "Сәлем! Hi 👋",
        "content_type": "text", "media_url": "", "sender_name": "Aigerim", "sender_phone": "77010009988",
        "metadata": {}, "edited": False, **change,
    }  # fmt: skip


def deliver(url, *messages, secret=SECRET, ts=None, delivery=None, extra=""):
    raw = json.dumps({"messages": messages}, ensure_ascii=False).encode()
    ts, delivery = str(ts or int(time.time())), delivery or str(uuid.uuid4())
    sign = hmac.new(secret.encode(), f"{ts}.{delivery}.".encode() + raw, hashlib.sha256).hexdigest()
    headers = {"X-Dialogs-Timestamp": ts, "X-Dialogs-Delivery-ID": delivery, "Content-Type": "application/json",
               "X-Dialogs-Signature-V2": f"{extra}sha256={sign}"}  # fmt: skip
    try:
        return urllib.request.urlopen(urllib.request.Request(url, raw, headers), timeout=5).status
    except urllib.error.HTTPError as error:
        return error.code


def wait(count):
    end = time.time() + 3
    while len(sent) < count and time.time() < end:
        time.sleep(0.02)
    time.sleep(0.2)
    return len(sent)


class Bot:
    port = 0
    command = []

    @classmethod
    def setUpClass(cls):
        cls.gateway = ThreadingHTTPServer(("127.0.0.1", 0), Gateway)
        threading.Thread(target=cls.gateway.serve_forever, daemon=True).start()
        env = {**os.environ, "DIALOGS_API": f"http://127.0.0.1:{cls.gateway.server_port}", "DIALOGS_KEY": "gw_test",
               "DIALOGS_SECRET": SECRET, "PORT": str(cls.port)}  # fmt: skip
        cls.bot = subprocess.Popen(cls.command, env=env, stdout=subprocess.DEVNULL)
        cls.url = f"http://127.0.0.1:{cls.port}/"
        for _ in range(100):
            try:
                if deliver(cls.url, secret="nobody") == 401:
                    return
            except OSError:
                time.sleep(0.05)
        raise RuntimeError("the bot did not start")

    @classmethod
    def tearDownClass(cls):
        cls.bot.terminate()
        cls.bot.wait()
        cls.gateway.shutdown()
        cls.gateway.server_close()

    def setUp(self):
        sent.clear()

    def test_answers_a_customer_once(self):
        delivery = str(uuid.uuid4())
        self.assertEqual(deliver(self.url, message(), delivery=delivery), 200)
        self.assertEqual(deliver(self.url, message(), delivery=delivery), 200)
        self.assertEqual(wait(1), 1)
        self.assertEqual({k: sent[0][k] for k in ("channel_id", "chat_id", "client_msg_id")},
                         {"channel_id": "32", "chat_id": "77010009988", "client_msg_id": "bot-8841"})  # fmt: skip
        self.assertIn("Сәлем! Hi 👋", sent[0]["text"])

    def test_refuses_forged_and_old_deliveries(self):
        self.assertEqual(deliver(self.url, message(), secret="wrong"), 401)
        self.assertEqual(deliver(self.url, message(), ts=int(time.time()) - 600), 401)
        self.assertEqual(wait(1) if sent else 0, 0)

    def test_accepts_both_signatures_during_rotation(self):
        self.assertEqual(deliver(self.url, message(), extra="sha256=" + "0" * 64 + ","), 200)
        self.assertEqual(wait(1), 1)

    def test_stays_silent(self):
        deliver(self.url, message(direction="outgoing", source="dialogs"), message(event="message.updated"),
                message(text=""), message(metadata={"notice": {"kind": "unsupported_type"}}),
                message(sender_phone="77015550000"))  # fmt: skip
        time.sleep(0.5)
        self.assertEqual(sent, [])


class PythonBot(Bot, unittest.TestCase):
    port = 18081
    command = [sys.executable, str(ROOT / "python/bot.py")]


class NodeBot(Bot, unittest.TestCase):
    port = 18082
    command = ["node", str(ROOT / "node/bot.mjs")]


if __name__ == "__main__":
    unittest.main()
