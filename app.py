"""pastry-orders-api — a demo service for the AWS Self-Service Platform.

Serves HTTP, logs every request and a periodic heartbeat so log visibility is
easy to see. Health check at / returns 200.
"""
import json
import logging
import os
import sys
import threading
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

logging.basicConfig(
    level=logging.INFO,
    stream=sys.stdout,
    format='{"ts":"%(asctime)s","level":"%(levelname)s","service":"pastry-orders-api","msg":"%(message)s"}',
)
log = logging.getLogger("orders")
PORT = int(os.environ.get("PORT", "8080"))
ORDERS = []


class Handler(BaseHTTPRequestHandler):
    def _send(self, code, body):
        payload = json.dumps(body).encode()
        self.send_response(code)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(payload)))
        self.end_headers()
        self.wfile.write(payload)

    def do_GET(self):
        log.info("GET %s from %s", self.path, self.client_address[0])
        if self.path == "/" or self.path.startswith("/health"):
            self._send(200, {"status": "ok", "orders": len(ORDERS)})
        elif self.path.rstrip("/").endswith("/orders"):
            self._send(200, {"orders": ORDERS})
        else:
            self._send(404, {"error": "not found", "path": self.path})

    def do_POST(self):
        length = int(self.headers.get("Content-Length", 0))
        raw = self.rfile.read(length) if length else b"{}"
        try:
            order = json.loads(raw or b"{}")
        except Exception:
            order = {"raw": raw.decode("utf-8", "replace")}
        order["id"] = len(ORDERS) + 1
        ORDERS.append(order)
        log.info("order placed id=%s item=%s", order["id"], order.get("item", "?"))
        self._send(201, {"placed": order})

    def log_message(self, *args):
        pass  # we do our own structured logging


def heartbeat():
    while True:
        log.info("heartbeat orders_total=%s", len(ORDERS))
        time.sleep(15)


if __name__ == "__main__":
    threading.Thread(target=heartbeat, daemon=True).start()
    log.info("pastry-orders-api starting on :%s", PORT)
    ThreadingHTTPServer(("0.0.0.0", PORT), Handler).serve_forever()
