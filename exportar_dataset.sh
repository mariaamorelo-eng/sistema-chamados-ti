#!/bin/bash

clear

# [FLUXO] Configuracao do Pipeline ETL - Sistema de Chamados de T.I.
API_CHAMADOS="http://localhost:1025/api/v1/chamados"
API_TECNICOS="http://localhost:1025/api/v1/tecnicos"
CSV_OUT="dataset_analitico.csv"

# Paleta de cores ANSI
CIANO="\033[1;36m"
VERMELHO="\033[1;31m"
AMARELO="\033[1;33m"
VERDE="\033[1;32m"
AZUL="\033[1;34m"
CINZA="\033[0;90m"
BRANCO="\033[1;37m"
RESET="\033[0m"

# [FLUXO] 1. Extracao (Extract) dos dados da API
DADOS_CHAMADOS=$(curl -s "$API_CHAMADOS")
DADOS_TECNICOS=$(curl -s "$API_TECNICOS")

# [ERRO] Validacao da resposta da API
if [ -z "$DADOS_CHAMADOS" ] || [ "$DADOS_CHAMADOS" == "[]" ]; then
  echo -e "${VERMELHO}[ERRO] Falha na extracao: API offline ou nenhum chamado cadastrado.${RESET}"
  exit 1
fi

if ! echo "$DADOS_CHAMADOS" | jq empty >/dev/null 2>&1; then
  echo -e "${VERMELHO}[ERRO] Resposta invalida da API (JSON malformado).${RESET}"
  exit 1
fi

# [TRANSF] 2. Transformacao e Carga (Transform & Load) para CSV
echo "$DADOS_CHAMADOS" | jq -r '(["ID","TITULO","DESCRICAO","STATUS","TECNICO_ID"] | @csv), (.[] | [.id, .titulo, .descricao, .status, (.tecnicoId // "N/A")] | @csv)' > "$CSV_OUT"

TOTAL=$(tail -n +2 "$CSV_OUT" | wc -l)
LARGURA=25

# ==============================================================================
# CABECALHO DO SISTEMA DE CHAMADOS DE T.I.
# ==============================================================================
echo -e "${CIANO}================================================================================${RESET}"
echo -e " ${BRANCO}BINARIO TECH - RELATORIO GERENCIAL DE CHAMADOS DE T.I.${RESET}"
echo -e " ${CINZA}Fonte: $API_CHAMADOS | Arquivo Exportado: $CSV_OUT${RESET}"
echo -e "${CIANO}================================================================================${RESET}"

# ==============================================================================
# GRAFICO 1: SITUACAO DA FILA DE SUPORTE (STATUS DOS CHAMADOS)
# ==============================================================================
echo ""
echo -e " ${BRANCO}1. SITUACAO DOS CHAMADOS DE T.I. (Total: $TOTAL chamados)${RESET}"
echo -e "${CINZA}--------------------------------------------------------------------------------${RESET}"
printf " %-23s | %-25s | %s\n" "STATUS DO ATENDIMENTO" "DISTRIBUICAO VISUAL" "VOLUME"
echo -e "${CINZA}--------------------------------------------------------------------------------${RESET}"

tail -n +2 "$CSV_OUT" | cut -d',' -f4 | tr -d '"' | sort | uniq -c | while read count status_raw; do
  case "$status_raw" in
    "ABERTO")       rotulo="Aguardando Atendimento"; COR="$VERMELHO" ;;
    "EM_ANDAMENTO") rotulo="Em Atendimento";         COR="$AMARELO" ;;
    "CONCLUIDO")    rotulo="Finalizado";             COR="$VERDE" ;;
    *)              rotulo="$status_raw";            COR="$BRANCO" ;;
  esac

  pct=$(awk "BEGIN {printf \"%.1f\", ($count/$TOTAL)*100}")
  cheio=$(awk "BEGIN {printf \"%d\", ($count/$TOTAL)*$LARGURA}")
  vazio=$((LARGURA - cheio))

  b_cheia=""; for ((i=0; i<cheio; i++)); do b_cheia+="█"; done
  b_vazia=""; for ((i=0; i<vazio; i++)); do b_vazia+="░"; done

  printf " %-23s | ${COR}%s${CINZA}%s${RESET} | %2d de %-2d (%5s%%)\n" \
    "$rotulo" "$b_cheia" "$b_vazia" "$count" "$TOTAL" "$pct"
done
echo -e "${CINZA}--------------------------------------------------------------------------------${RESET}"

# ==============================================================================
# GRAFICO 2: DISTRIBUICAO DE CHAMADOS POR TECNICO DE SUPORTE
# ==============================================================================
echo ""
echo -e " ${BRANCO}2. CARGA DE TRABALHO POR TECNICO DE T.I.${RESET}"
echo -e "${CINZA}--------------------------------------------------------------------------------${RESET}"
printf " %-23s | %-25s | %s\n" "TECNICO RESPONSAVEL" "DISTRIBUICAO VISUAL" "CHAMADOS"
echo -e "${CINZA}--------------------------------------------------------------------------------${RESET}"

tail -n +2 "$CSV_OUT" | cut -d',' -f5 | tr -d '"' | sort | uniq -c | while read count tec_id; do
  if [ "$tec_id" == "N/A" ]; then
    nome_tec="Sem Tecnico Atribuido"
  else
    # Busca o nome real do tecnico na API de tecnicos
    nome_api=$(echo "$DADOS_TECNICOS" | jq -r ".[] | select(.id == $tec_id) | .nome" 2>/dev/null)
    if [ -n "$nome_api" ]; then
      nome_tec="$nome_api (ID $tec_id)"
    else
      nome_tec="Tecnico ID $tec_id"
    fi
  fi

  pct=$(awk "BEGIN {printf \"%.1f\", ($count/$TOTAL)*100}")
  cheio=$(awk "BEGIN {printf \"%d\", ($count/$TOTAL)*$LARGURA}")
  vazio=$((LARGURA - cheio))

  b_cheia=""; for ((i=0; i<cheio; i++)); do b_cheia+="█"; done
  b_vazia=""; for ((i=0; i<vazio; i++)); do b_vazia+="░"; done

  printf " %-23s | ${AZUL}%s${CINZA}%s${RESET} | %2d de %-2d (%5s%%)\n" \
    "$nome_tec" "$b_cheia" "$b_vazia" "$count" "$TOTAL" "$pct"
done
echo -e "${CINZA}--------------------------------------------------------------------------------${RESET}"

# ==============================================================================
# LEGENDA EXPLICATIVA DO DOMINIO DE T.I.
# ==============================================================================
echo -e " ${BRANCO}LEGENDA:${RESET}"
echo -e "   ${VERMELHO}█${RESET} Vermelho : Aguardando Atendimento (Chamado aberto na fila)"
echo -e "   ${AMARELO}█${RESET} Amarelo  : Em Atendimento (Tecnico atuando no chamado)"
echo -e "   ${VERDE}█${RESET} Verde    : Finalizado (Chamado concluido e resolvido)"
echo -e "   ${AZUL}█${RESET} Azul     : Chamados alocados por Tecnico de Suporte"
echo -e "${CIANO}================================================================================${RESET}"
echo ""
