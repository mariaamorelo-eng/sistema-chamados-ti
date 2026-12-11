#!/usr/bin/env python3
import json
import sqlite3
import sys
import urllib.request
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
DB_PATH = BASE_DIR / "dados_persistentes" / "chamados_sistema.db"
API = "http://127.0.0.1:1025"


def get_conn():
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    conn.execute("""
        CREATE TABLE IF NOT EXISTS tecnicos (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nome TEXT NOT NULL,
            especialidade TEXT NOT NULL,
            UNIQUE(nome, especialidade)
        )
    """)
    conn.execute("""
        CREATE TABLE IF NOT EXISTS chamados (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            titulo TEXT NOT NULL,
            descricao TEXT NOT NULL,
            status TEXT NOT NULL,
            tecnico_id INTEGER,
            criado_em TEXT DEFAULT CURRENT_TIMESTAMP,
            UNIQUE(titulo, descricao, status)
        )
    """)
    return conn


def get_list(path):
    with urllib.request.urlopen(f"{API}{path}", timeout=5) as r:
        data = json.loads(r.read().decode("utf-8"))
    return data if isinstance(data, list) else []


def post_item(path, payload):
    req = urllib.request.Request(
        f"{API}{path}",
        data=json.dumps(payload, ensure_ascii=False).encode("utf-8"),
        method="POST",
        headers={"Content-Type": "application/json"},
    )
    with urllib.request.urlopen(req, timeout=5) as r:
        return r.status


def salvar_da_api():
    conn = get_conn()
    cur = conn.cursor()
    for t in get_list("/api/v1/tecnicos"):
        nome = str(t.get("nome", "")).strip()
        esp = str(t.get("especialidade", "")).strip()
        if nome and esp:
            cur.execute("INSERT OR IGNORE INTO tecnicos (nome, especialidade) VALUES (?, ?)", (nome, esp))
    for c in get_list("/api/v1/chamados"):
        titulo = str(c.get("titulo", "")).strip()
        desc = str(c.get("descricao", "")).strip()
        status = str(c.get("status", "ABERTO")).strip()
        tec_id = c.get("tecnicoId")
        if titulo:
            cur.execute(
                "INSERT OR IGNORE INTO chamados (titulo, descricao, status, tecnico_id) VALUES (?, ?, ?, ?)",
                (titulo, desc, status, tec_id),
            )
    conn.commit()
    nt = cur.execute("SELECT COUNT(*) FROM tecnicos").fetchone()[0]
    nc = cur.execute("SELECT COUNT(*) FROM chamados").fetchone()[0]
    conn.close()
    print(f"Sincronizado no SQLite -> {nt} técnicos, {nc} chamados.")


def restaurar_para_api():
    conn = get_conn()
    cur = conn.cursor()
    atuais_t = get_list("/api/v1/tecnicos")
    atuais_c = get_list("/api/v1/chamados")

    keys_t = {(str(x.get("nome", "")).strip().lower(), str(x.get("especialidade", "")).strip().lower()) for x in atuais_t}
    add_t = 0
    for nome, esp in cur.execute("SELECT nome, especialidade FROM tecnicos ORDER BY id"):
        k = (nome.lower(), esp.lower())
        if k not in keys_t:
            post_item("/api/v1/tecnicos", {"nome": nome, "especialidade": esp})
            keys_t.add(k)
            add_t += 1

    keys_c = {(str(x.get("titulo", "")).strip(), str(x.get("descricao", "")).strip()) for x in atuais_c}
    add_c = 0
    for titulo, desc, status, tec_id in cur.execute("SELECT titulo, descricao, status, tecnico_id FROM chamados ORDER BY id"):
        k = (titulo.strip(), desc.strip())
        if k not in keys_c:
            payload = {"titulo": titulo, "descricao": desc, "status": status}
            if tec_id is not None:
                payload["tecnicoId"] = tec_id
            post_item("/api/v1/chamados", payload)
            keys_c.add(k)
            add_c += 1

    conn.close()
    print(f"Restaurado na API -> +{add_t} técnicos, +{add_c} chamados.")


if __name__ == "__main__":
    modo = sys.argv[1] if len(sys.argv) > 1 else "sync"
    if modo == "restore":
        restaurar_para_api()
    elif modo == "both":
        restaurar_para_api()
        salvar_da_api()
    else:
        salvar_da_api()
