#!/usr/bin/env bash
set -e

cd "$HOME/sistema-chamados-ti"

if ! curl -sf http://127.0.0.1:1025/api/v1/chamados >/dev/null 2>&1; then
    nohup node server.js >/tmp/api_chamados.log 2>&1 &
    sleep 1.5
fi

pkill -f "http.server 8080" >/dev/null 2>&1 || true
pkill -f "servidor_web_proxy.py" >/dev/null 2>&1 || true
nohup python3 ./servidor_web_proxy.py >/tmp/web_dashboard.log 2>&1 &
sleep 0.8

IP_LOCAL=$(hostname -I 2>/dev/null | awk '{print $1}')
[ -z "$IP_LOCAL" ] && IP_LOCAL="localhost"

echo ""
echo "DASHBOARD TI"
echo "------------------------------------------------------------"
echo "Sala  : http://${IP_LOCAL}:8080/dashboard.html
Abrir Chamado : http://10.85.198.243:8080/abrir_chamado.html"
echo "Sala  : http://${IP_LOCAL}:8080/dashboard.html"
echo "------------------------------------------------------------"
echo "Autores: Felipe Pereira Limeira de Souza & Maria Eduarda Morelo Dias"
echo ""
