#!/usr/bin/env bash
set -e

cd "$HOME/sistema-chamados-ti"
chmod +x ./exportar_dataset.sh
./exportar_dataset.sh
