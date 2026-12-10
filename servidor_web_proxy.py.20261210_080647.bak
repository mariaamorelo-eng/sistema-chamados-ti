#!/usr/bin/env python3
import http.server
import json
import urllib.error
import urllib.request

HOST = "0.0.0.0"
PORT = 8080
API_BASE = "http://127.0.0.1:1025"


class DashboardProxyHandler(http.server.SimpleHTTPRequestHandler):
    def log_message(self, format, *args):
        # Mantém o log limpo; erros reais continuam sendo tratados no proxy
        pass

    def _send_json(self, status_code, payload):
        body = json.dumps(payload, ensure_ascii=False).encode("utf-8")
        self.send_response(status_code)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(body)

    def _check_api_health(self):
        try:
            req = urllib.request.Request(f"{API_BASE}/api/v1/chamados", method="GET")
            with urllib.request.urlopen(req, timeout=2.5) as resp:
                return resp.status == 200
        except Exception:
            return False

    def _proxy(self, method):
        target_url = f"{API_BASE}{self.path}"
        content_length = int(self.headers.get("Content-Length", 0))
        body = self.rfile.read(content_length) if content_length > 0 else None

        req = urllib.request.Request(target_url, data=body, method=method)
        for h in ("Content-Type", "Accept"):
            if self.headers.get(h):
                req.add_header(h, self.headers.get(h))

        try:
            with urllib.request.urlopen(req, timeout=8) as resp:
                resp_bytes = resp.read()
                self.send_response(resp.status)
                self.send_header(
                    "Content-Type",
                    resp.headers.get("Content-Type", "application/json; charset=utf-8"),
                )
                self.send_header("Content-Length", str(len(resp_bytes)))
                self.send_header("Cache-Control", "no-store")
                self.end_headers()
                self.wfile.write(resp_bytes)
        except urllib.error.HTTPError as err:
            err_bytes = err.read()
            self.send_response(err.code)
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.send_header("Content-Length", str(len(err_bytes)))
            self.end_headers()
            self.wfile.write(err_bytes)
        except Exception as exc:
            self._send_json(502, {"erro": "API indisponível no momento", "detalhe": str(exc)})

    def do_GET(self):
        if self.path.startswith("/__health"):
            ok = self._check_api_health()
            self._send_json(200 if ok else 503, {"api_online": ok, "api_porta": 1025, "proxy_porta": PORT})
            return
        if self.path.startswith("/api/"):
            self._proxy("GET")
            return
        if self.path == "/":
            self.path = "/dashboard.html"
        super().do_GET()

    def do_POST(self):
        if self.path.startswith("/api/"):
            self._proxy("POST")
            return
        self._send_json(404, {"erro": "Rota não encontrada"})

    def do_PUT(self):
        if self.path.startswith("/api/"):
            self._proxy("PUT")
            return
        self._send_json(404, {"erro": "Rota não encontrada"})

    def do_PATCH(self):
        if self.path.startswith("/api/"):
            self._proxy("PATCH")
            return
        self._send_json(404, {"erro": "Rota não encontrada"})

    def do_DELETE(self):
        if self.path.startswith("/api/"):
            self._proxy("DELETE")
            return
        self._send_json(404, {"erro": "Rota não encontrada"})


if __name__ == "__main__":
    server = http.server.ThreadingHTTPServer((HOST, PORT), DashboardProxyHandler)
    print(f"Servidor proxy rodando em http://{HOST}:{PORT}")
    server.serve_forever()
