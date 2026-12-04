#!/usr/bin/env python3
from pathlib import Path

html_path = Path.home() / "sistema-chamados-ti" / "dashboard.html"
texto = html_path.read_text(encoding="utf-8")

alvo_select = """        <select id="filtro-status" onchange="renderizar()">
          <option value="TODOS">Todos os status</option>
          <option value="ABERTO">Aguardando (ABERTO)</option>
          <option value="EM_ANDAMENTO">Em Atendimento (EM_ANDAMENTO)</option>
          <option value="CONCLUIDO">Finalizado (CONCLUIDO)</option>
        </select>"""

novo_select = """        <select id="filtro-status" onchange="renderizar()">
          <option value="TODOS">Todos os status</option>
          <option value="SEMANA_PASSADA">Chamados da semana passada</option>
          <option value="ABERTO">Aguardando (ABERTO)</option>
          <option value="EM_ANDAMENTO">Em Atendimento (EM_ANDAMENTO)</option>
          <option value="CONCLUIDO">Finalizado (CONCLUIDO)</option>
        </select>"""

helper_js = """    function extrairDataChamado(c) {
      if (!c || typeof c !== "object") return null;
      const campos = [
        "dataAbertura", "data_abertura", "criadoEm", "criado_em",
        "createdAt", "created_at", "data", "date", "timestamp"
      ];
      for (const k of campos) {
        if (c[k]) {
          const d = new Date(c[k]);
          if (!Number.isNaN(d.getTime())) return d;
        }
      }
      return null;
    }

    function ehDaSemanaPassada(c) {
      const d = extrairDataChamado(c);
      if (!d) return false;
      const agora = new Date();
      const hojeMeiaNoite = new Date(agora.getFullYear(), agora.getMonth(), agora.getDate());
      const diaSemana = hojeMeiaNoite.getDay(); // 0=Dom, 1=Seg...
      const diffSegundaAtual = diaSemana === 0 ? 6 : diaSemana - 1;
      const inicioSemanaAtual = new Date(hojeMeiaNoite);
      inicioSemanaAtual.setDate(hojeMeiaNoite.getDate() - diffSegundaAtual);

      const inicioSemanaPassada = new Date(inicioSemanaAtual);
      inicioSemanaPassada.setDate(inicioSemanaAtual.getDate() - 7);

      return d >= inicioSemanaPassada && d < inicioSemanaAtual;
    }

"""

alvo_filtro = """      const lista = filtro === "TODOS"
        ? dadosChamados
        : dadosChamados.filter(c => normalizarStatus(c.status ?? c.situacao) === filtro);"""

novo_filtro = """      const lista = filtro === "TODOS"
        ? dadosChamados
        : filtro === "SEMANA_PASSADA"
          ? dadosChamados.filter(c => ehDaSemanaPassada(c))
          : dadosChamados.filter(c => normalizarStatus(c.status ?? c.situacao) === filtro);"""

if alvo_select in texto:
    texto = texto.replace(alvo_select, novo_select, 1)

if "function ehDaSemanaPassada(c)" not in texto and "function renderizar()" in texto:
    texto = texto.replace("    function renderizar()", helper_js + "    function renderizar()", 1)

if alvo_filtro in texto:
    texto = texto.replace(alvo_filtro, novo_filtro, 1)

html_path.write_text(texto, encoding="utf-8")
print("Filtro 'Chamados da semana passada' aplicado em dashboard.html.")
