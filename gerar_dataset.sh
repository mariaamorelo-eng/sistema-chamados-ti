#!/bin/bash

# [FLUXO] Define o endpoint da API de chamados e o nome do arquivo CSV de saída
API_URL='http://localhost:1025/api/v1/chamados'
OUTPUT_CSV='dataset_analitico.csv'

# [FLUXO] Verifica se a API está acessível antes de tentar extrair os dados
# [ERRO] Se o curl falhar (API offline ou porta incorreta), exibe erro e encerra o script
if ! curl -s --fail "$API_URL" > /dev/null; then
  echo "[ERRO] Não foi possível acessar a API em $API_URL. Verifique se o servidor está rodando."
  exit 1
fi

# [FLUXO] Extrai o JSON da API via curl -> [TRANSF] Monta o cabeçalho e converte cada objeto em linha CSV -> Salva em arquivo
# Nota: ajuste os campos (ex.: .prioridade) caso a sua API use outros nomes de propriedades
curl -s -X GET "$API_URL" | \
  jq -r '
    (["ID","TITULO","STATUS","TECNICO_ID"] | @csv),
    (.[] | [.id, .titulo, .status, (.tecnicoId // "SEM_TECNICO")] | @csv)
  ' > "$OUTPUT_CSV"

# [TRANSF] Conta quantas linhas de dados foram geradas (descontando a linha de cabeçalho)
TOTAL_REGISTROS=$(( $(wc -l < "$OUTPUT_CSV") - 1 ))

# [FLUXO] Exibe confirmação da geração do dataset analítico
echo "Dataset gerado com sucesso em '$OUTPUT_CSV' ($TOTAL_REGISTROS chamados exportados)."


