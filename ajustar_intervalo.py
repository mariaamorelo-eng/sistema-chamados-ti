#!/usr/bin/env python3
from pathlib import Path

html_path = Path.home() / "sistema-chamados-ti" / "dashboard.html"
texto = html_path.read_text(encoding="utf-8")

antigo = "setInterval(carregarDados, 4000);"
novo = "setInterval(carregarDados, 2000);"

if antigo in texto:
    html_path.write_text(texto.replace(antigo, novo, 1), encoding="utf-8")
    print("Intervalo alterado de 4s para 2s.")
else:
    print("Intervalo de 4000ms não encontrado no dashboard.html.")
