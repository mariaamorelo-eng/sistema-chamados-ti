#!/usr/bin/env bash
set -e

cd "$HOME/sistema-chamados-ti"

if ! curl -sf http://localhost:1025/api/v1/chamados >/dev/null 2>&1; then
    nohup node server.js >/tmp/api_chamados.log 2>&1 &
    sleep 1.5
fi

python3 "$PWD/banco_sync.py" restore || true

python3 ./painel_chamados.py

LOG_WEB="/tmp/web_dashboard_${USER}.log"
if ! pgrep -f "python3.*dashboard_web.py" >/dev/null 2>&1; then
  nohup python3 "$PWD/dashboard_web.py" >> "$LOG_WEB" 2>&1 &
fi
