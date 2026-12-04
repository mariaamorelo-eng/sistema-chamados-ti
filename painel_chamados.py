#!/usr/bin/env python3
import csv
import json
import os
import re
import shutil
import sys
import urllib.request
from collections import Counter
from datetime import datetime

BASE_URL = "http://localhost:1025/api/v1"
CHAMADOS_URL = f"{BASE_URL}/chamados"
TECNICOS_URL = f"{BASE_URL}/tecnicos"
CSV_PATH = "dataset_analitico.csv"

RESET = "\033[0m"
BOLD = "\033[1m"
DIM = "\033[2m"
CYAN = "\033[96m"
GREEN = "\033[92m"
YELLOW = "\033[93m"
RED = "\033[91m"
BLUE = "\033[94m"
MAGENTA = "\033[95m"
WHITE = "\033[97m"

ANSI_RE = re.compile(r"\x1b\[[0-9;]*m")


def vis_len(s: str) -> int:
    return len(ANSI_RE.sub("", s))


def pad_vis(s: str, largura: int, align: str = "left") -> str:
    atual = vis_len(s)
    if atual >= largura:
        return s
    diff = largura - atual
    if align == "right":
        return (" " * diff) + s
    if align == "center":
        esq = diff // 2
        dir_ = diff - esq
        return (" " * esq) + s + (" " * dir_)
    return s + (" " * diff)


def pct(valor: int, total: int) -> str:
    if total <= 0:
        return "0,0%"
    return f"{(valor / total) * 100:.1f}%".replace(".", ",")


def truncar(texto: str, limite: int) -> str:
    texto = str(texto or "").strip()
    if limite <= 0:
        return ""
    if len(texto) <= limite:
        return texto
    if limite == 1:
        return "…"
    return texto[: limite - 1] + "…"


def buscar_json(url: str):
    with urllib.request.urlopen(url, timeout=5) as resp:
        return json.loads(resp.read().decode("utf-8"))


def carregar_dados() -> tuple[list[dict], list[dict]]:
    try:
        raw_chamados = buscar_json(CHAMADOS_URL)
        if isinstance(raw_chamados, dict):
            chamados = raw_chamados.get("chamados") or raw_chamados.get("data") or []
        elif isinstance(raw_chamados, list):
            chamados = raw_chamados
        else:
            chamados = []

        tecnicos: list[dict] = []
        try:
            raw_tecnicos = buscar_json(TECNICOS_URL)
            if isinstance(raw_tecnicos, list):
                tecnicos = raw_tecnicos
            elif isinstance(raw_tecnicos, dict):
                tecnicos = raw_tecnicos.get("tecnicos") or raw_tecnicos.get("data") or []
        except Exception:
            tecnicos = []

        return chamados, tecnicos
    except Exception as exc:
        print(f"{RED}Erro ao ligar à API ({CHAMADOS_URL}): {exc}{RESET}")
        sys.exit(1)


def exportar_csv(chamados: list[dict]) -> None:
    colunas = ["ID", "TITULO", "DESCRICAO", "STATUS", "TECNICO_ID"]
    with open(CSV_PATH, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=colunas)
        writer.writeheader()
        for c in chamados:
            tid = c.get("tecnicoId")
            writer.writerow({
                "ID": c.get("id", ""),
                "TITULO": c.get("titulo", ""),
                "DESCRICAO": c.get("descricao", ""),
                "STATUS": c.get("status", ""),
                "TECNICO_ID": tid if tid is not None else "N/A",
            })


def estilo_status(st_raw: str) -> tuple[str, str]:
    st = str(st_raw or "ABERTO").strip().upper()
    if st == "ABERTO":
        return "Aguardando Atendimento", RED
    if st == "EM_ANDAMENTO":
        return "Em Atendimento", YELLOW
    if st in {"CONCLUIDO", "FINALIZADO"}:
        return "Finalizado", GREEN
    return st.replace("_", " ").title(), WHITE


def ler_tecla() -> str:
    if os.name == "nt":
        import msvcrt
        return msvcrt.getwch().lower()

    try:
        import termios
        import tty

        fd = sys.stdin.fileno()
        if not os.isatty(fd):
            return input().strip().lower()[:1]

        old_settings = termios.tcgetattr(fd)
        try:
            tty.setraw(fd)
            ch = sys.stdin.read(1)
            if ch == "\x03":
                return "q"
            return ch.lower()
        finally:
            termios.tcsetattr(fd, termios.TCSADRAIN, old_settings)
    except Exception:
        try:
            return input().strip().lower()[:1]
        except EOFError:
            return "q"


def grafico_medio_vertical(
    titulo_secao: str,
    itens: list[tuple[str, int, str]],
    total: int,
    largura_caixa: int,
    altura_barra: int = 8,
) -> list[str]:
    linhas: list[str] = [
        f"  {BOLD}{truncar(titulo_secao, largura_caixa - 4)}{RESET}",
        f"  {DIM}{'─' * (largura_caixa - 4)}{RESET}",
        "",
    ]

    if not itens:
        linhas.append(f"    {DIM}Sem dados para exibir.{RESET}")
        return linhas

    n = len(itens)
    sep_plain = " │ "
    sep_colored = f" {DIM}│{RESET} "
    margem = 2
    util = max(n * 13, largura_caixa - margem * 2 - len(sep_plain) * (n - 1))

    base_w = util // n
    resto = util % n
    larguras_col = [base_w + (1 if i < resto else 0) for i in range(n)]

    max_val = max([qtd for _, qtd, _ in itens] + [1])
    alturas_cheias: list[int] = []
    for _, qtd, _ in itens:
        if qtd <= 0:
            alturas_cheias.append(0)
        else:
            alturas_cheias.append(max(1, min(altura_barra, round((qtd / max_val) * altura_barra))))

    # Valor e percentagem acima das colunas
    cols_val: list[str] = []
    for idx, (_, qtd, cor) in enumerate(itens):
        cw = larguras_col[idx]
        txt_val = truncar(f"{qtd} ({pct(qtd, total)})", cw)
        cols_val.append(f"{cor}{BOLD}{txt_val:^{cw}}{RESET}")
    linhas.append((" " * margem) + sep_colored.join(cols_val) + (" " * margem))
    linhas.append("")

    # Barras verticais de altura 8
    for nivel in range(altura_barra, 0, -1):
        cols_str: list[str] = []
        for idx, (_, _, cor) in enumerate(itens):
            cw = larguras_col[idx]
            bloco_w = min(9, max(4, cw // 4))
            if alturas_cheias[idx] >= nivel:
                celula = f"{cor}{'█' * bloco_w}{RESET}"
            else:
                celula = f"{DIM}{'·' * bloco_w}{RESET}"
            cols_str.append(pad_vis(celula, cw, "center"))
        linhas.append((" " * margem) + sep_colored.join(cols_str) + (" " * margem))

    # Base e rótulo
    cols_base: list[str] = []
    for idx in range(n):
        cw = larguras_col[idx]
        traco_w = max(8, min(cw - 2, cw))
        cols_base.append(pad_vis(f"{DIM}{'─' * traco_w}{RESET}", cw, "center"))
    linhas.append((" " * margem) + sep_colored.join(cols_base) + (" " * margem))

    cols_rot: list[str] = []
    for idx, (rotulo, _, cor) in enumerate(itens):
        cw = larguras_col[idx]
        rot_txt = truncar(rotulo, cw)
        cols_rot.append(f"{cor}{BOLD}{rot_txt:^{cw}}{RESET}")
    linhas.append((" " * margem) + sep_colored.join(cols_rot) + (" " * margem))

    return linhas


def secao_chamados(
    chamados: list[dict],
    mapa_tecnicos: dict[int, dict],
    largura_caixa: int,
) -> list[str]:
    col_id = 5
    col_st = 24
    restante = max(44, largura_caixa - 4 - (col_id + col_st + 12))
    col_tit = max(16, restante // 3)
    col_tec = max(16, restante // 3)
    col_desc = max(12, restante - col_tit - col_tec)

    linhas: list[str] = [
        f"  {BOLD}CHAMADOS CADASTRADOS ({len(chamados)}){RESET}",
        f"  {DIM}{'─' * (largura_caixa - 4)}{RESET}",
        "",
    ]
    cab = (
        f"  {DIM}{'ID':<{col_id}} │ {'STATUS':<{col_st}} │ {'TITULO':<{col_tit}} │ "
        f"{'TECNICO':<{col_tec}} │ {'DESCRICAO':<{col_desc}}{RESET}"
    )
    linhas.append(pad_vis(cab, largura_caixa))
    linhas.append(f"  {DIM}{'─' * (largura_caixa - 4)}{RESET}")

    if chamados:
        for c in chamados:
            cid = truncar(f"#{c.get('id', '-')}", col_id)
            rotulo_st, cor_st = estilo_status(c.get("status"))
            st_txt = truncar(rotulo_st, col_st)
            titulo = truncar(c.get("titulo", ""), col_tit)
            desc = truncar(c.get("descricao", ""), col_desc)

            tid = c.get("tecnicoId")
            if tid is not None and int(tid) in mapa_tecnicos:
                tec_nome = truncar(mapa_tecnicos[int(tid)].get("nome", "Tecnico"), col_tec)
            elif tid is not None:
                tec_nome = truncar(f"ID {tid}", col_tec)
            else:
                tec_nome = truncar("Sem Tecnico", col_tec)

            linha = (
                f"  {DIM}{cid:<{col_id}}{RESET} {DIM}│{RESET} "
                f"{cor_st}{BOLD}{st_txt:<{col_st}}{RESET} {DIM}│{RESET} "
                f"{WHITE}{titulo:<{col_tit}}{RESET} {DIM}│{RESET} "
                f"{BLUE}{tec_nome:<{col_tec}}{RESET} {DIM}│{RESET} "
                f"{DIM}{desc:<{col_desc}}{RESET}"
            )
            linhas.append(pad_vis(linha, largura_caixa))
    else:
        linhas.append(pad_vis(f"  {DIM}Nenhum chamado encontrado.{RESET}", largura_caixa))

    return linhas


def secao_tecnicos(
    tecnicos: list[dict],
    cont_tecnico: Counter,
    total_chamados: int,
    largura_caixa: int,
) -> list[str]:
    col_id = 5
    col_carga = 18
    restante = max(38, largura_caixa - 4 - (col_id + col_carga + 9))
    col_nome = max(16, restante // 2)
    col_esp = max(14, restante - col_nome)

    linhas: list[str] = [
        f"  {BOLD}TECNICOS CADASTRADOS ({len(tecnicos)}){RESET}",
        f"  {DIM}{'─' * (largura_caixa - 4)}{RESET}",
        "",
    ]
    cab = (
        f"  {DIM}{'ID':<{col_id}} │ {'NOME':<{col_nome}} │ "
        f"{'ESPECIALIDADE':<{col_esp}} │ {'CARGA':>{col_carga}}{RESET}"
    )
    linhas.append(pad_vis(cab, largura_caixa))
    linhas.append(f"  {DIM}{'─' * (largura_caixa - 4)}{RESET}")

    if tecnicos:
        for t in tecnicos:
            tid = int(t.get("id", 0))
            nome_raw = str(t.get("nome", "Tecnico"))
            nome = truncar(nome_raw, col_nome)
            esp = truncar(str(t.get("especialidade", "-")), col_esp)
            qtd = cont_tecnico.get(f"{nome_raw} (ID {tid})", 0)
            carga_txt = f"{qtd} ({pct(qtd, total_chamados)})"
            linha = (
                f"  {DIM}{f'#{tid}':<{col_id}}{RESET} {DIM}│{RESET} "
                f"{WHITE}{BOLD}{nome:<{col_nome}}{RESET} {DIM}│{RESET} "
                f"{MAGENTA}{esp:<{col_esp}}{RESET} {DIM}│{RESET} "
                f"{BLUE}{BOLD}{carga_txt:>{col_carga}}{RESET}"
            )
            linhas.append(pad_vis(linha, largura_caixa))
    else:
        linhas.append(pad_vis(f"  {DIM}Nenhum tecnico cadastrado.{RESET}", largura_caixa))

    return linhas


def renderizar_tela(
    opcao: str,
    chamados: list[dict],
    tecnicos: list[dict],
    agora: str,
    aviso: str = "",
) -> None:
    size = shutil.get_terminal_size(fallback=(120, 36))
    cols = max(84, size.columns)
    # Meio-termo entre compacto e largo
    w = min(114, cols - 4)

    total = len(chamados)
    mapa_tecnicos: dict[int, dict] = {
        int(t["id"]): t for t in tecnicos if isinstance(t, dict) and t.get("id") is not None
    }

    cont_status = Counter()
    cont_tecnico = Counter()
    cont_especialidade = Counter()

    for c in chamados:
        rotulo_st, _ = estilo_status(c.get("status"))
        cont_status[rotulo_st] += 1

        tid = c.get("tecnicoId")
        if tid is not None:
            tid_int = int(tid)
            tec_obj = mapa_tecnicos.get(tid_int)
            nome = tec_obj.get("nome", f"Tecnico ID {tid_int}") if tec_obj else f"Tecnico ID {tid_int}"
            esp = str(tec_obj.get("especialidade") or "Sem Esp.").strip() if tec_obj else "Sem Esp."
            label = f"{nome} (ID {tid_int})"
        else:
            esp = "Sem Esp."
            label = "Sem Tecnico Atribuido"

        cont_tecnico[label] += 1
        cont_especialidade[esp] += 1

    aguardando = cont_status.get("Aguardando Atendimento", 0)
    em_atend = cont_status.get("Em Atendimento", 0)
    finalizados = cont_status.get("Finalizado", 0)

    os.system("clear" if os.name != "nt" else "cls")
    linhas: list[str] = []

    linhas.append(f" {CYAN}{BOLD}{'═' * w}{RESET}")
    linhas.append(
        f"  {WHITE}{BOLD}{truncar('BINARIO TECH — CHAMADOS DE T.I.', w - 23)}{RESET}  "
        f"{DIM}{agora}{RESET}"
    )
    linhas.append(
        f"  {RED}{BOLD}■ Aguardando: {aguardando}{RESET}    "
        f"{YELLOW}{BOLD}■ Em Atend.: {em_atend}{RESET}    "
        f"{GREEN}{BOLD}■ Finalizados: {finalizados}{RESET}    "
        f"{WHITE}{BOLD}● Total: {total}{RESET}    "
        f"{DIM}CSV: {CSV_PATH}{RESET}"
    )
    linhas.append(f" {CYAN}{BOLD}{'═' * w}{RESET}")
    linhas.append("")

    if opcao == "1":
        itens = [
            ("Aguardando", aguardando, RED),
            ("Em Atendimento", em_atend, YELLOW),
            ("Finalizado", finalizados, GREEN),
        ]
        corpo = grafico_medio_vertical(
            f"1. SITUACAO DOS CHAMADOS (Total: {total})",
            itens,
            total,
            w,
            altura_barra=8,
        )
    elif opcao == "2":
        itens_tec: list[tuple[str, int, str]] = []
        for t in tecnicos:
            tid = int(t.get("id", 0))
            nome_raw = str(t.get("nome", "Tecnico"))
            qtd = cont_tecnico.get(f"{nome_raw} (ID {tid})", 0)
            itens_tec.append((f"{nome_raw} #{tid}", qtd, BLUE))
        corpo = grafico_medio_vertical(
            f"2. CARGA POR TECNICO ({len(tecnicos)} cadastrados)",
            itens_tec,
            total,
            w,
            altura_barra=8,
        )
    elif opcao == "3":
        itens_esp = [(esp, qtd, MAGENTA) for esp, qtd in cont_especialidade.most_common()]
        corpo = grafico_medio_vertical(
            "3. CHAMADOS POR ESPECIALIDADE",
            itens_esp,
            total,
            w,
            altura_barra=8,
        )
    elif opcao == "4":
        corpo = secao_chamados(chamados, mapa_tecnicos, w)
    elif opcao == "5":
        corpo = secao_tecnicos(tecnicos, cont_tecnico, total, w)
    else:
        itens = [
            ("Aguardando", aguardando, RED),
            ("Em Atendimento", em_atend, YELLOW),
            ("Finalizado", finalizados, GREEN),
        ]
        corpo = grafico_medio_vertical(
            f"1. SITUACAO DOS CHAMADOS (Total: {total})",
            itens,
            total,
            w,
            altura_barra=8,
        )

    linhas.extend(corpo)
    linhas.append("")

    if aviso:
        linhas.append(f"  {GREEN}{truncar(aviso, w - 4)}{RESET}")

    def item_menu(tecla: str, label: str, ativa: bool) -> str:
        if ativa:
            return f"{CYAN}{BOLD}[{tecla}] {label}{RESET}"
        return f"{DIM}[{tecla}] {label}{RESET}"

    menu_linha = (
        f"  {item_menu('1', 'Status', opcao == '1')}   "
        f"{item_menu('2', 'Tecnicos', opcao == '2')}   "
        f"{item_menu('3', 'Especialidades', opcao == '3')}   "
        f"{item_menu('4', 'Chamados', opcao == '4')}   "
        f"{item_menu('5', 'Lista Tec.', opcao == '5')}   "
        f"{YELLOW}[R] CSV{RESET}   "
        f"{RED}[Q] Sair{RESET}"
    )
    linhas.append(f" {CYAN}{BOLD}{'═' * w}{RESET}")
    linhas.append(pad_vis(menu_linha, w))
    linhas.append(f" {CYAN}{BOLD}{'═' * w}{RESET}")

    print("\n".join(linhas))


def main() -> None:
    chamados, tecnicos = carregar_dados()
    exportar_csv(chamados)
    agora = datetime.now().strftime("%d/%m/%Y %H:%M:%S")
    opcao_ativa = "1"
    aviso = ""

    while True:
        renderizar_tela(opcao_ativa, chamados, tecnicos, agora, aviso)
        aviso = ""
        tecla = ler_tecla()

        if tecla in {"1", "2", "3", "4", "5"}:
            opcao_ativa = tecla
        elif tecla == "r":
            chamados, tecnicos = carregar_dados()
            exportar_csv(chamados)
            agora = datetime.now().strftime("%d/%m/%Y %H:%M:%S")
            aviso = f"Atualizado ({agora}) e salvo em {CSV_PATH}."
        elif tecla == "q":
            os.system("clear" if os.name != "nt" else "cls")
            break


if __name__ == "__main__":
    main()
