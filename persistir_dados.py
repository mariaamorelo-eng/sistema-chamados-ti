#!/usr/bin/env python3
import json
import os
import sys
import urllib.error
import urllib.request
from pathlib import Path


import sys as _sys
if len(_sys.argv) != 2 or _sys.argv[1] != "save":
    print("Uso: python3 persistir_dados.py save")
    _sys.exit(1)


API_BASE = os.environ.get("API_CHAMADOS_URL", "http://localhost:1025").rstrip("/")
DATA_DIR = Path(__file__).resolve().parent / "dados_persistentes"
DATA_DIR.mkdir(parents=True, exist_ok=True)

CHAMADOS_FILE = DATA_DIR / "chamados.json"
TECNICOS_FILE = DATA_DIR / "tecnicos.json"


def get_json(path):
    req = urllib.request.Request(f"{API_BASE}{path}", method="GET")
    with urllib.request.urlopen(req, timeout=5) as resp:
        return json.loads(resp.read().decode("utf-8"))


def post_json(path, payload):
    data = json.dumps(payload, ensure_ascii=False).encode("utf-8")
    req = urllib.request.Request(
        f"{API_BASE}{path}",
        data=data,
        method="POST",
        headers={"Content-Type": "application/json"},
    )
    with urllib.request.urlopen(req, timeout=5) as resp:
        return resp.status


def extract_list(obj, keys):
    if isinstance(obj, list):
        return obj
    if isinstance(obj, dict):
        for k in keys:
            if isinstance(obj.get(k), list):
                return obj[k]
    return []


def sync_save():
    chamados = extract_list(get_json("/api/v1/chamados"), ["chamados", "data", "items"])
    tecnicos = extract_list(get_json("/api/v1/tecnicos"), ["tecnicos", "data", "items"])
    if chamados:
        CHAMADOS_FILE.write_text(json.dumps(chamados, ensure_ascii=False, indent=2), encoding="utf-8")
    if tecnicos:
        TECNICOS_FILE.write_text(json.dumps(tecnicos, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"Salvos em disco: {len(chamados)} chamados, {len(tecnicos)} técnicos.")


def restore_if_empty():
    atuais_c = extract_list(get_json("/api/v1/chamados"), ["chamados", "data", "items"])
    atuais_t = extract_list(get_json("/api/v1/tecnicos"), ["tecnicos", "data", "items"])

    restaurados_t = 0
    if not atuais_t and TECNICOS_FILE.exists():
        salvos_t = json.loads(TECNICOS_FILE.read_text(encoding="utf-8"))
        for t in salvos_t:
            if isinstance(t, dict):
                payload = {k: v for k, v in t.items() if k not in ("id", "_id")}
                try:
                    post_json("/api/v1/tecnicos", payload)
                    restaurados_t += 1
                except Exception:
                    pass

    restaurados_c = 0
    if not atuais_c and CHAMADOS_FILE.exists():
        salvos_c = json.loads(CHAMADOS_FILE.read_text(encoding="utf-8"))
        for c in salvos_c:
            if isinstance(c, dict):
                payload = {k: v for k, v in c.items() if k not in ("id", "_id")}
                try:
                    post_json("/api/v1/chamados", payload)
                    restaurados_c += 1
                except Exception:
                    pass

    print(f"Restauração verificada: {restaurados_c} chamados e {restaurados_t} técnicos reenviados.")


def main():
    mode = sys.argv[1] if len(sys.argv) > 1 else "restore"
    try:
        if mode == "save":
            sync_save()
        else:
            restore_if_empty()
            sync_save()
    except urllib.error.URLError as e:
        print(f"API indisponível em {API_BASE}: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()
