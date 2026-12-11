import json
from datetime import datetime
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
DADOS_DIR = BASE_DIR / "dados_persistentes"
LOG_ADMIN_PATH = DADOS_DIR / "historico_admin.jsonl"


def registrar_evento_admin(
    acao: str,
    chamado_id=None,
    titulo: str = "",
    tecnico: str = "",
    tecnico_anterior: str = "",
    status_anterior: str = "",
    status_novo: str = "",
    admin_nome: str = "admin",
    detalhes: str = "",
):
    DADOS_DIR.mkdir(parents=True, exist_ok=True)
    registro = {
        "timestamp": datetime.now().isoformat(timespec="seconds"),
        "perfil": "admin",
        "admin": admin_nome or "admin",
        "acao": acao,
        "chamado_id": str(chamado_id) if chamado_id is not None else "",
        "titulo": titulo or "",
        "tecnico": tecnico or "",
        "tecnico_anterior": tecnico_anterior or "",
        "status_anterior": status_anterior or "",
        "status_novo": status_novo or "",
        "detalhes": detalhes or "",
    }
    with LOG_ADMIN_PATH.open("a", encoding="utf-8") as f:
        f.write(json.dumps(registro, ensure_ascii=False) + "\n")
    return registro


def listar_historico_admin(limite: int = 200):
    if not LOG_ADMIN_PATH.exists():
        return []
    linhas = LOG_ADMIN_PATH.read_text(encoding="utf-8").splitlines()
    itens = []
    for linha in linhas[-limite:]:
        linha = linha.strip()
        if not linha:
            continue
        try:
            obj = json.loads(linha)
            if obj.get("perfil") == "admin":
                itens.append(obj)
        except json.JSONDecodeError:
            continue
    return list(reversed(itens))


if __name__ == "__main__":
    registrar_evento_admin(
        acao="historico_inicializado",
        detalhes="Log de chamados e técnicos vinculado ao perfil admin ativado.",
    )
    print(f"OK: histórico do perfil admin salvo em {LOG_ADMIN_PATH}")
