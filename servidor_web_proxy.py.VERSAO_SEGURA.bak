from pathlib import Path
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
                if method in ("POST", "PUT", "PATCH", "DELETE") and 200 <= resp.status < 300:
                    _sync_sqlite_bg()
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
        


        if self.path.startswith("/__save"):
            import subprocess
            res = subprocess.run(
                ["python3", str(Path(__file__).resolve().parent / "persistir_dados.py"), "save"],
                capture_output=True, text=True, timeout=10
            )
            ok = (res.returncode == 0)
            self._send_json(200 if ok else 500, {
                "saved": ok,
                "output": (res.stdout or res.stderr).strip()
            })
            return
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
        if self.path.startswith("/__delete"):
            import json
            length = int(self.headers.get("Content-Length", "0") or "0")
            raw = self.rfile.read(length).decode("utf-8") if length > 0 else "{}"
            try:
                payload = json.loads(raw)
            except Exception:
                payload = {}

            role_hdr = (self.headers.get("X-User-Role") or "").strip().lower()
            role_body = str(payload.get("role") or payload.get("perfil") or "").strip().lower()
            is_admin = (role_hdr == "admin") or (role_body == "admin") or ("admin=1" in self.path)
            if not is_admin:
                self._send_json(403, {"erro": "Acesso negado: apenas admin pode excluir chamados"})
                return

            base_dir = Path(__file__).resolve().parent / "dados_persistentes"
            base_dir.mkdir(parents=True, exist_ok=True)
            chamados_file = base_dir / "chamados.json"
            excluidos_file = base_dir / "excluidos.json"

            excluidos = []
            if excluidos_file.exists():
                try:
                    excluidos = json.loads(excluidos_file.read_text(encoding="utf-8"))
                except Exception:
                    excluidos = []

            target_id = payload.get("id")
            target_titulo = str(payload.get("titulo", "")).strip().lower()
            target_desc = str(payload.get("descricao", "")).strip().lower()

            if target_id is not None and target_id not in excluidos:
                excluidos.append(target_id)
                excluidos_file.write_text(json.dumps(excluidos, ensure_ascii=False, indent=2), encoding="utf-8")

            removidos = 0
            if chamados_file.exists():
                try:
                    lista = json.loads(chamados_file.read_text(encoding="utf-8"))
                except Exception:
                    lista = []
                nova_lista = []
                for item in lista:
                    if not isinstance(item, dict):
                        continue
                    mesmo_id = (target_id is not None and str(item.get("id")) == str(target_id))
                    mesmo_par = (
                        target_titulo != ""
                        and str(item.get("titulo", "")).strip().lower() == target_titulo
                        and str(item.get("descricao", "")).strip().lower() == target_desc
                    )
                    if mesmo_id or mesmo_par:
                        removidos += 1
                        continue
                    nova_lista.append(item)
                chamados_file.write_text(json.dumps(nova_lista, ensure_ascii=False, indent=2), encoding="utf-8")

            self._send_json(200, {"deleted": True, "removed_from_disk": removidos, "id": target_id})
            return

        if self.path.startswith("/api/"):
            self._proxy("POST")
            _sync_sqlite_bg()
            _sync_sqlite_bg()
            return
        self._send_json(404, {"erro": "Rota não encontrada"})

    def do_PUT(self):
        if self.path.startswith("/api/"):
            self._proxy("PUT")
            _sync_sqlite_bg()
            _sync_sqlite_bg()
            return
        self._send_json(404, {"erro": "Rota não encontrada"})

    def do_PATCH(self):
        if self.path.startswith("/api/"):
            self._proxy("PATCH")
            _sync_sqlite_bg()
            _sync_sqlite_bg()
            return
        self._send_json(404, {"erro": "Rota não encontrada"})

    def do_DELETE(self):
        if self.path.startswith("/api/"):
            self._proxy("DELETE")
            _sync_sqlite_bg()
            _sync_sqlite_bg()
            return
        self._send_json(404, {"erro": "Rota não encontrada"})


if __name__ == "__main__":
    server = http.server.ThreadingHTTPServer((HOST, PORT), DashboardProxyHandler)
    print(f"Servidor proxy rodando em http://{HOST}:{PORT}")
    server.serve_forever()


import subprocess as _sp
from pathlib import Path as _Path

import subprocess as _sp
import threading as _th
from pathlib import Path as _Path

def _run_sync_once():
    base = str(_Path(__file__).resolve().parent)
    try:
        res = _sp.run(
            ["python3", str(_Path(base) / "banco_sync.py"), "sync"],
            cwd=base,
            capture_output=True,
            text=True,
            timeout=10,
        )
        with open("/tmp/sync_bg.log", "a", encoding="utf-8") as f:
            f.write(f"[rc={res.returncode}] out={res.stdout.strip()} err={res.stderr.strip()}\n")
    except Exception as e:
        try:
            with open("/tmp/sync_bg.log", "a", encoding="utf-8") as f:
                f.write(f"Erro sync thread: {e}\n")
        except Exception:
            pass

def _sync_sqlite_bg():
    _th.Thread(target=_run_sync_once, daemon=True).start()
