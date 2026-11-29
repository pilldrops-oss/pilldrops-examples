"""A stand-in private service: a tiny inventory API that listens on this machine only."""

import json
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

ITEMS = {"sku-1": {"name": "widget", "stock": 12}, "sku-2": {"name": "gadget", "stock": 0}}


class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path == "/items":
            body = ITEMS
        elif self.path.startswith("/items/") and self.path[7:] in ITEMS:
            body = ITEMS[self.path[7:]]
        else:
            self.send_error(404)
            return
        data = json.dumps(body).encode()
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def log_message(self, fmt, *args):
        print("inventory:", fmt % args, flush=True)


ThreadingHTTPServer(("127.0.0.1", 8099), Handler).serve_forever()
