#!/usr/bin/env python3
import getpass
import json
import os
import urllib.error
import urllib.request
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlparse

API_BASE = os.environ.get("API_CHAMADOS_URL", "http://localhost:1025").rstrip("/")
HOST = os.environ.get("DASHBOARD_HOST", "0.0.0.0")
PORT = int(os.environ.get("DASHBOARD_PORT", "8080"))
USER_NAME = os.environ.get("USER") or getpass.getuser() or "utilizador"

HTML_PAGE = """<!DOCTYPE html>
<html lang="pt-PT">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>Dashboard Operacional TI — Gráficos Dinâmicos</title>
  <style>
    :root {
      --bg: #0b1020;
      --surface: #121a30;
      --surface-2: #18233f;
      --border: #26355d;
      --text: #eef2ff;
      --muted: #94a3b8;
      --accent: #38bdf8;
      --accent-2: #6366f1;
      --ok: #22c55e;
      --warn: #f59e0b;
      --crit: #ef4444;
    }
    * { box-sizing: border-box; }
    body {
      margin: 0;
      font-family: Inter, system-ui, -apple-system, Segoe UI, Roboto, sans-serif;
      background: var(--bg);
      color: var(--text);
      line-height: 1.45;
    }
    header {
      position: sticky;
      top: 0;
      z-index: 20;
      background: rgba(11, 16, 32, 0.92);
      backdrop-filter: blur(10px);
      border-bottom: 1px solid var(--border);
      padding: 12px 20px;
      display: flex;
      flex-wrap: wrap;
      gap: 12px;
      align-items: center;
      justify-content: space-between;
    }
    header h1 { margin: 0; font-size: 1.05rem; font-weight: 700; }
    header span.sub { font-size: 0.78rem; color: var(--muted); }
    .pill {
      display: inline-flex;
      align-items: center;
      gap: 6px;
      padding: 5px 10px;
      border-radius: 999px;
      font-size: 0.76rem;
      font-weight: 600;
      background: var(--surface-2);
      border: 1px solid var(--border);
    }
    .dot { width: 8px; height: 8px; border-radius: 50%; background: var(--muted); }
    .dot.ok { background: var(--ok); }
    .dot.err { background: var(--crit); }
    .container { max-width: 1440px; margin: 0 auto; padding: 18px 20px 36px; }
    .kpis {
      display: grid;
      grid-template-columns: repeat(auto-fit, minmax(165px, 1fr));
      gap: 12px;
      margin-bottom: 16px;
    }
    .kpi {
      background: var(--surface);
      border: 1px solid var(--border);
      border-radius: 12px;
      padding: 14px;
    }
    .kpi .label { font-size: 0.74rem; color: var(--muted); text-transform: uppercase; }
    .kpi .value { font-size: 1.6rem; font-weight: 800; margin-top: 4px; }
    .card {
      background: var(--surface);
      border: 1px solid var(--border);
      border-radius: 12px;
      padding: 16px;
      margin-bottom: 16px;
    }
    .card-top {
      display: flex;
      flex-wrap: wrap;
      gap: 10px;
      align-items: center;
      justify-content: space-between;
      margin-bottom: 14px;
    }
    .card-top h2 { margin: 0; font-size: 0.98rem; }
    .controls {
      display: flex;
      flex-wrap: wrap;
      gap: 8px;
      align-items: center;
    }
    select, input, button {
      background: var(--surface-2);
      color: var(--text);
      border: 1px solid var(--border);
      border-radius: 8px;
      padding: 7px 11px;
      font-size: 0.83rem;
    }
    button { cursor: pointer; font-weight: 600; }
    button.active {
      background: linear-gradient(135deg, var(--accent-2), var(--accent));
      border-color: transparent;
      color: #fff;
    }
    .chart-stage {
      display: grid;
      grid-template-columns: 1.6fr 1fr;
      gap: 16px;
      align-items: center;
    }
    @media (max-width: 920px) { .chart-stage { grid-template-columns: 1fr; } }
    canvas {
      width: 100%;
      max-width: 100%;
      height: 300px;
      display: block;
      background: var(--surface-2);
      border: 1px solid var(--border);
      border-radius: 10px;
    }
    .legend {
      display: flex;
      flex-direction: column;
      gap: 8px;
      font-size: 0.84rem;
    }
    .legend-item {
      display: flex;
      justify-content: space-between;
      align-items: center;
      background: var(--surface-2);
      border: 1px solid var(--border);
      border-radius: 8px;
      padding: 8px 12px;
    }
    .legend-left { display: flex; align-items: center; gap: 8px; }
    .swatch { width: 12px; height: 12px; border-radius: 3px; flex-shrink: 0; }
    .table-wrap { overflow-x: auto; }
    table { width: 100%; border-collapse: collapse; font-size: 0.84rem; }
    th, td {
      padding: 9px 10px;
      border-bottom: 1px solid var(--border);
      text-align: left;
    }
    th { color: var(--muted); font-size: 0.74rem; text-transform: uppercase; }
    footer {
      max-width: 1440px;
      margin: 0 auto 24px;
      padding: 0 20px;
      font-size: 0.76rem;
      color: var(--muted);
      display: flex;
      flex-wrap: wrap;
      justify-content: space-between;
      gap: 8px;
    }
  </style>
</head>
<body>
  <header>
    <div>
      <h1>Dashboard Operacional TI</h1>
      <span class="sub">API: __API_BASE__ · Proxy: :__PORT__</span>
    </div>
    <div class="controls">
      <div class="pill"><span id="apiDot" class="dot"></span><span id="apiText">Verificando...</span></div>
      <div class="pill"><span class="dot ok"></span><span>Utilizador: __USER_NAME__</span></div>
      <button onclick="refreshAll()">Atualizar</button>
    </div>
  </header>

  <div class="container">
    <section class="kpis">
      <div class="kpi"><div class="label">Total de Chamados</div><div id="kpiTotal" class="value">0</div></div>
      <div class="kpi"><div class="label">Abertos</div><div id="kpiAbertos" class="value">0</div></div>
      <div class="kpi"><div class="label">Em Andamento</div><div id="kpiAndamento" class="value">0</div></div>
      <div class="kpi"><div class="label">Concluídos</div><div id="kpiConcluidos" class="value">0</div></div>
      <div class="kpi"><div class="label">Taxa de Conclusão</div><div id="kpiTaxa" class="value">0%</div></div>
    </section>

    <section class="card">
      <div class="card-top">
        <h2 id="chartTitle">Gráfico: Chamados por Status</h2>

        <div class="controls">
          <label for="chartMetricFilter" style="font-size:0.8rem;color:var(--muted)">Filtro do gráfico:</label>
          <select id="chartMetricFilter" onchange="renderChart()">
            <option value="status">Chamados por Status</option>
            <option value="tecnico">Carga por Técnico</option>
            <option value="especialidade">Especialidade dos Técnicos</option>
            <option value="atribuicao">Atribuição de Chamados</option>
          </select>

          <select id="statusScopeFilter" onchange="renderAll()" title="Filtrar base de chamados por status">
            <option value="">Todos os status</option>
            <option value="ABERTO">Aberto</option>
            <option value="EM_ANDAMENTO">Em Andamento</option>
            <option value="CONCLUIDO">Concluído</option>
          </select>

          <button id="btn-bar" class="active" onclick="setChartType('bar', this)">Barras</button>
          <button id="btn-donut" onclick="setChartType('donut', this)">Rosca</button>
          <button id="btn-pie" onclick="setChartType('pie', this)">Pizza</button>
        </div>
      </div>

      <div class="chart-stage">
        <canvas id="mainChart" width="760" height="300"></canvas>
        <div id="chartLegend" class="legend"></div>
      </div>
    </section>

    <section class="card">
      <div class="card-top">
        <h2>Chamados Detalhados</h2>
        <input id="searchBox" type="text" placeholder="Filtrar por título, status ou técnico..." oninput="renderTable()" style="min-width:240px" />
      </div>
      <div class="table-wrap">
        <table>
          <thead>
            <tr>
              <th>ID</th>
              <th>Título</th>
              <th>Status</th>
              <th>Técnico</th>
              <th>Especialidade</th>
              <th>Ação</th>
            </tr>
          </thead>
          <tbody id="ticketsTable">
            <tr><td colspan="6">A carregar...</td></tr>
          </tbody>
        </table>
      </div>
    </section>
  </div>

  <footer>
    <span id="syncStatus">Sincronizado</span>
    <span>server.js preservado · Logs por utilizador (__USER_NAME__)</span>
  </footer>

  <script>
    const PALETTE = ["#3b82f6", "#22c55e", "#f59e0b", "#ef4444", "#a855f7", "#06b6d4"];
    let tickets = [];
    let technicians = [];
    let chartType = "bar";

    function extractList(payload, keys) {
      if (Array.isArray(payload)) return payload;
      if (payload && typeof payload === "object") {
        for (const k of keys) {
          if (Array.isArray(payload[k])) return payload[k];
        }
      }
      return [];
    }

    function normalizeStatus(raw) {
      const s = String(raw || "ABERTO").trim().toUpperCase().replace(/\s+/g, "_");
      if (s.includes("ANDAMENTO")) return "EM_ANDAMENTO";
      if (s.includes("CONCLU") || s.includes("RESOLV") || s.includes("FECHAD")) return "CONCLUIDO";
      return "ABERTO";
    }

    function getTicketTech(t) {
      return String(t.tecnico || t.tecnico_nome || t.tecnicoNome || t.responsavel || "").trim();
    }

    function getTicketSpec(t) {
      const direct = String(t.especialidade || t.area || "").trim();
      if (direct) return direct;
      const techName = getTicketTech(t).toLowerCase();
      const found = technicians.find(k => String(k.nome || k.name || "").trim().toLowerCase() === techName);
      return found ? String(found.especialidade || found.area || "Geral").trim() : "Geral";
    }

    function escapeHtml(str) {
      return String(str ?? "")
        .replace(/&/g, "&amp;")
        .replace(/</g, "&lt;")
        .replace(/>/g, "&gt;")
        .replace(/"/g, "&quot;");
    }

    async function apiGet(path) {
      const res = await fetch("/proxy" + path);
      if (!res.ok) throw new Error("HTTP " + res.status);
      return res.json();
    }

    async function refreshAll() {
      const dot = document.getElementById("apiDot");
      const txt = document.getElementById("apiText");
      try {
        const [tData, kData] = await Promise.all([
          apiGet("/api/v1/chamados"),
          apiGet("/api/v1/tecnicos").catch(() => [])
        ]);
        tickets = extractList(tData, ["chamados", "data", "dados", "items", "results"]);
        technicians = extractList(kData, ["tecnicos", "data", "dados", "items", "results"]);
        dot.className = "dot ok";
        txt.textContent = "API :1025 online";
        document.getElementById("syncStatus").textContent =
          "Última atualização: " + new Date().toLocaleTimeString("pt-PT");
        renderAll();
      } catch (err) {
        dot.className = "dot err";
        txt.textContent = "API :1025 offline";
        document.getElementById("syncStatus").textContent = "Falha na API: " + err.message;
      }
    }

    function getScopedTickets() {
      const scope = document.getElementById("statusScopeFilter").value;
      if (!scope) return tickets;
      return tickets.filter(t => normalizeStatus(t.status) === scope);
    }

    function renderAll() {
      const scoped = getScopedTickets();
      const total = scoped.length;
      const abertos = scoped.filter(t => normalizeStatus(t.status) === "ABERTO").length;
      const andamento = scoped.filter(t => normalizeStatus(t.status) === "EM_ANDAMENTO").length;
      const concluidos = scoped.filter(t => normalizeStatus(t.status) === "CONCLUIDO").length;
      const taxa = total ? Math.round((concluidos / total) * 100) : 0;

      document.getElementById("kpiTotal").textContent = total;
      document.getElementById("kpiAbertos").textContent = abertos;
      document.getElementById("kpiAndamento").textContent = andamento;
      document.getElementById("kpiConcluidos").textContent = concluidos;
      document.getElementById("kpiTaxa").textContent = taxa + "%";

      renderChart();
      renderTable();
    }

    function setChartType(type, btn) {
      chartType = type;
      document.querySelectorAll("[id^='btn-']").forEach(b => b.classList.remove("active"));
      if (btn) btn.classList.add("active");
      renderChart();
    }

    function buildChartSeries(metric, scoped) {
      const counts = {};
      if (metric === "status") {
        scoped.forEach(t => {
          const st = normalizeStatus(t.status);
          counts[st] = (counts[st] || 0) + 1;
        });
        return { title: "Gráfico: Chamados por Status", entries: Object.entries(counts) };
      }
      if (metric === "tecnico") {
        technicians.forEach(k => {
          const nome = String(k.nome || k.name || "").trim();
          if (nome) counts[nome] = 0;
        });
        scoped.forEach(t => {
          const nome = getTicketTech(t) || "Sem técnico";
          counts[nome] = (counts[nome] || 0) + 1;
        });
        return { title: "Gráfico: Carga por Técnico", entries: Object.entries(counts) };
      }
      if (metric === "especialidade") {
        technicians.forEach(k => {
          const esp = String(k.especialidade || k.area || "Geral").trim();
          if (!(esp in counts)) counts[esp] = 0;
        });
        scoped.forEach(t => {
          const esp = getTicketSpec(t);
          counts[esp] = (counts[esp] || 0) + 1;
        });
        return { title: "Gráfico: Especialidade nos Chamados", entries: Object.entries(counts) };
      }
      let atrib = 0;
      let naoAtrib = 0;
      scoped.forEach(t => {
        if (getTicketTech(t)) atrib += 1;
        else naoAtrib += 1;
      });
      return {
        title: "Gráfico: Atribuição de Chamados",
        entries: [["Atribuídos", atrib], ["Não atribuídos", naoAtrib]]
      };
    }

    function renderChart() {
      const metric = document.getElementById("chartMetricFilter").value;
      const scoped = getScopedTickets();
      const { title, entries } = buildChartSeries(metric, scoped);
      document.getElementById("chartTitle").textContent = title;

      const legend = document.getElementById("chartLegend");
      const canvas = document.getElementById("mainChart");
      const ctx = canvas.getContext("2d");
      const w = canvas.width;
      const h = canvas.height;
      ctx.clearRect(0, 0, w, h);

      if (!entries.length) {
        legend.innerHTML = '<div class="legend-item">Sem dados para exibir.</div>';
        return;
      }

      const totalSum = entries.reduce((acc, [, v]) => acc + v, 0);
      legend.innerHTML = entries.map(([label, val], idx) => {
        const color = PALETTE[idx % PALETTE.length];
        const pct = totalSum ? Math.round((val / totalSum) * 100) : 0;
        return `
          <div class="legend-item">
            <div class="legend-left">
              <span class="swatch" style="background:${color}"></span>
              <span>${escapeHtml(label)}</span>
            </div>
            <strong>${val} (${pct}%)</strong>
          </div>`;
      }).join("");

      if (chartType === "bar") {
        const maxVal = Math.max(...entries.map(([, v]) => v), 1);
        const padLeft = 52;
        const padRight = 24;
        const padTop = 26;
        const padBottom = 46;
        const plotW = w - padLeft - padRight;
        const plotH = h - padTop - padBottom;

        ctx.strokeStyle = "#334155";
        ctx.fillStyle = "#94a3b8";
        ctx.font = "12px sans-serif";

        const steps = Math.min(maxVal, 5);
        for (let i = 0; i <= steps; i++) {
          const val = Math.round((maxVal * i) / steps);
          const y = padTop + plotH - (plotH * val) / maxVal;
          ctx.beginPath();
          ctx.moveTo(padLeft, y);
          ctx.lineTo(w - padRight, y);
          ctx.stroke();
          ctx.fillText(String(val), 14, y + 4);
        }

        const slotW = plotW / entries.length;
        const barW = Math.min(68, slotW * 0.56);
        entries.forEach(([label, val], idx) => {
          const x = padLeft + idx * slotW + (slotW - barW) / 2;
          const barH = (plotH * val) / maxVal;
          const y = padTop + plotH - barH;
          ctx.fillStyle = PALETTE[idx % PALETTE.length];
          ctx.fillRect(x, y, barW, barH);

          ctx.fillStyle = "#eef2ff";
          ctx.fillText(String(val), x + barW / 2 - 4, y - 6);

          ctx.fillStyle = "#cbd5e1";
          const shortLabel = label.length > 16 ? label.slice(0, 15) + "…" : label;
          ctx.fillText(shortLabel, x, h - 18);
        });
        return;
      }

      const cx = w / 2;
      const cy = h / 2;
      const radius = Math.min(w, h) * 0.36;
      const innerR = chartType === "donut" ? radius * 0.56 : 0;

      if (totalSum === 0) {
        ctx.strokeStyle = "#475569";
        ctx.lineWidth = 2;
        ctx.beginPath();
        ctx.arc(cx, cy, radius, 0, Math.PI * 2);
        ctx.stroke();
        return;
      }

      let startAngle = -Math.PI / 2;
      entries.forEach(([, val], idx) => {
        const slice = (val / totalSum) * Math.PI * 2;
        const endAngle = startAngle + slice;
        ctx.fillStyle = PALETTE[idx % PALETTE.length];
        ctx.beginPath();
        ctx.moveTo(cx, cy);
        ctx.arc(cx, cy, radius, startAngle, endAngle);
        ctx.closePath();
        ctx.fill();
        startAngle = endAngle;
      });

      if (innerR > 0) {
        ctx.fillStyle = "#18233f";
        ctx.beginPath();
        ctx.arc(cx, cy, innerR, 0, Math.PI * 2);
        ctx.fill();
      }
    }

    function renderTable() {
      const q = document.getElementById("searchBox").value.trim().toLowerCase();
      const rows = getScopedTickets().filter(t => {
        const hay = [
          t.id ?? "",
          t.titulo || t.title || "",
          normalizeStatus(t.status),
          getTicketTech(t),
          getTicketSpec(t)
        ].join(" ").toLowerCase();
        return !q || hay.includes(q);
      });

      const tbody = document.getElementById("ticketsTable");
      if (!rows.length) {
        tbody.innerHTML = '<tr><td colspan="6" style="color:#94a3b8">Nenhum chamado encontrado.</td></tr>';
        return;
      }

      tbody.innerHTML = rows.map((t, i) => {
        const id = String(t.id ?? t._id ?? (i + 1));
        const titulo = t.titulo || t.title || "(Sem título)";
        const st = normalizeStatus(t.status);
        const tech = getTicketTech(t) || "Sem técnico";
        const spec = getTicketSpec(t);
        return `
          <tr>
            <td>#${escapeHtml(id)}</td>
            <td>${escapeHtml(titulo)}</td>
            <td>${escapeHtml(st)}</td>
            <td>${escapeHtml(tech)}</td>
            <td>${escapeHtml(spec)}</td>
            <td><button onclick='navigator.clipboard?.writeText(${JSON.stringify(id)})'>Copiar ID</button></td>
          </tr>`;
      }).join("");
    }

    refreshAll();
  </script>
</body>
</html>
"""

HTML_PAGE = (
    HTML_PAGE.replace("__API_BASE__", API_BASE)
    .replace("__PORT__", str(PORT))
    .replace("__USER_NAME__", USER_NAME)
)


class Handler(BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.1"

    def log_message(self, fmt, *args):
        return

    def _send(self, code, ctype, body_bytes):
        self.send_response(code)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(body_bytes)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(body_bytes)

    def do_GET(self):
        parsed = urlparse(self.path)
        if parsed.path in ("/", "/index.html"):
            self._send(200, "text/html; charset=utf-8", HTML_PAGE.encode("utf-8"))
            return
        if parsed.path.startswith("/proxy/"):
            target = parsed.path[len("/proxy"):] + (("?" + parsed.query) if parsed.query else "")
            req = urllib.request.Request(API_BASE + target, method="GET")
            try:
                with urllib.request.urlopen(req, timeout=5) as resp:
                    self._send(
                        resp.status,
                        resp.headers.get("Content-Type", "application/json; charset=utf-8"),
                        resp.read(),
                    )
            except urllib.error.HTTPError as e:
                self._send(e.code, "application/json; charset=utf-8", e.read() or b"{}")
            except Exception as e:
                msg = json.dumps({"error": str(e)}, ensure_ascii=False).encode("utf-8")
                self._send(502, "application/json; charset=utf-8", msg)
            return
        self._send(404, "application/json; charset=utf-8", b'{"error":"Not found"}')


class Server(ThreadingHTTPServer):
    allow_reuse_address = True
    daemon_threads = True


def main():
    srv = Server((HOST, PORT), Handler)
    print(f"Dashboard rodando em http://localhost:{PORT} -> {API_BASE} (user: {USER_NAME})")
    try:
        srv.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        srv.server_close()


if __name__ == "__main__":
    main()
