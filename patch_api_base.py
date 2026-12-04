#!/usr/bin/env python3
from pathlib import Path

html_path = Path.home() / "sistema-chamados-ti" / "dashboard.html"
texto = html_path.read_text(encoding="utf-8")

antigo = 'const API_BASE = "http://" + window.location.hostname + ":1025/api/v1";'
novo = 'const API_BASE = window.location.origin + "/api/v1";'

if antigo in texto:
    html_path.write_text(texto.replace(antigo, novo, 1), encoding="utf-8")
    print("API_BASE atualizado para mesma origem (/api/v1).")
elif novo in texto:
    print("API_BASE já estava em /api/v1.")
else:
    print("Linha API_BASE não encontrada; verifique o dashboard.html.")
