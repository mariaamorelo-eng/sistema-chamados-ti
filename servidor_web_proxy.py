#!/usr/bin/env python3
import http.server
import os
import urllib.error
import urllib.request

DIR = os.path.dirname(os.path.abspath(__file__))
API_BASE = "http://127.0.0.1:1025"


class Handler(http.server.SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=DIR, **kwargs)

    def do_GET(self):
        if self.path.startswith("/api/"):
            alvo = API_BASE + self.path
            try:
                with urllib.request.urlopen(alvo, timeout=5) as resp:
                    corpo = resp.read()
                    self.send_response(resp.status)
                    self.send_header(
                        "Content-Type",
                        resp.headers.get("Content-Type", "application/json; charset=utf-8"),
                    )
                    self.send_header("Content-Length", str(len(corpo)))
                    self.end_headers()
                    self.wfile.write(corpo)
            except urllib.error.HTTPError as e:
                corpo = e.read()
                self.send_response(e.code)
                self.send_header("Content-Type", "application/json; charset=utf-8")
                self.end_headers()
                self.wfile.write(corpo)
            except Exception as exc:
                msg = f'{{"erro":"Falha ao conectar na API local: {exc}"}}'.encode("utf-8")
                self.send_response(502)
                self.send_header("Content-Type", "application/json; charset=utf-8")
                self.end_headers()
                self.wfile.write(msg)
        else:
            if self.path == "/" or self.path == "/dashboard":
                self.path = "/dashboard.html"
            super().do_GET()

    def log_message(self, format, *args):
        pass


if __name__ == "__main__":
    server = http.server.ThreadingHTTPServer(("0.0.0.0", 8080), Handler)
    server.serve_forever()
