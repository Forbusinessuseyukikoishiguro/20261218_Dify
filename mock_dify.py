"""Difyの代わりに応答する練習用モック。MODE=ok / 429 / 500"""
import json, os
from http.server import BaseHTTPRequestHandler, HTTPServer

class H(BaseHTTPRequestHandler):
    def do_POST(self):
        q = json.loads(self.rfile.read(int(self.headers["Content-Length"])))["query"]
        code = {"429": 429, "500": 500}.get(os.environ.get("MODE", "ok"), 200)
        self.send_response(code)
        self.send_header("Content-Type", "application/json")
        self.end_headers()
        self.wfile.write(json.dumps({"answer": "モック回答: " + q}).encode())

HTTPServer(("127.0.0.1", 8765), H).serve_forever()
