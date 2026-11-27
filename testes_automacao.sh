#!/bin/bash

// [FLUXO] Define o nome do ficheiro onde será guardado o log de execução
LOG_FILE="resultado_execucao.log"
// [FLUXO] Define a URL base da API de Chamados de T.I.
BASE_URL="http://localhost:1025/api/v1"

# Redireciona a saida do script para a tela e grava no arquivo de log
// [FLUXO] Envia stdout e stderr para o ecrã e para o ficheiro de log em simultâneo
exec > >(tee -a "$LOG_FILE") 2>&1

// [FLUXO] Imprime o cabeçalho inicial da suíte de testes
echo "================================================================="
echo "   AUTOMACAO DE TESTES HTTP - SISTEMA DE CHAMADOS DE T.I.       "
// [TRANSF] Obtém e formata a data/hora atual do sistema para o cabeçalho
echo "   DATA DE EXECUCAO: $(date)"
echo "================================================================="


echo -e "\n--- [1/12] GET /tecnicos (Listar todos os tecnicos) ---"
// [FLUXO] Envia requisição GET e formata a resposta JSON com jq
curl -s -X GET "$BASE_URL/tecnicos" | jq .

echo -e "\n--- [2/12] GET /tecnicos?especialidade=Redes (Filtrar por Query Param) ---"
// [FLUXO] Envia GET com o parâmetro ?especialidade=Redes e formata o JSON
curl -s -X GET "$BASE_URL/tecnicos?especialidade=Redes" | jq .

echo -e "\n--- [3/12] POST /tecnicos (Cadastrar novo tecnico - Status 201) ---"
// [FLUXO] Envia POST com JSON no corpo e formata o objeto criado
curl -s -X POST "$BASE_URL/tecnicos" \
  -H "Content-Type: application/json" \
  -d '{"nome":"Mariana Lima","especialidade":"Hardware"}' | jq .

echo -e "\n--- [4/12] POST /tecnicos (Teste de Validacao - Status 400 Bad Request) ---"
// [ERRO] Envia POST incompleto com -i para inspecionar o status HTTP 400 e os cabeçalhos
curl -s -i -X POST "$BASE_URL/tecnicos" \
  -H "Content-Type: application/json" \
  -d '{"nome":"Incompleto"}'

echo -e "\n--- [5/12] PUT /tecnicos/1 (Substituir dados do tecnico ID 1) ---"
// [FLUXO] Envia PUT com os novos dados completos e formata a resposta
curl -s -X PUT "$BASE_URL/tecnicos/1" \
  -H "Content-Type: application/json" \
  -d '{"nome":"Carlos Silva Santos","especialidade":"Seguranca da Informacao"}' | jq .

echo -e "\n--- [6/12] PATCH /tecnicos/2/especialidade (Atualizacao parcial da especialidade) ---"
// [FLUXO] Envia PATCH apenas com o campo especialidade e formata a resposta
curl -s -X PATCH "$BASE_URL/tecnicos/2/especialidade" \
  -H "Content-Type: application/json" \
  -d '{"especialidade":"DevOps"}' | jq .

echo -e "\n--- [7/12] GET /chamados?status=ABERTO (Filtrar chamados por status) ---"
// [FLUXO] Envia GET com ?status=ABERTO e formata o resultado
curl -s -X GET "$BASE_URL/chamados?status=ABERTO" | jq .

echo -e "\n--- [8/12] POST /chamados (Abrir novo chamado vinculado ao tecnico 3) ---"
// [FLUXO] Envia POST para criar o chamado vinculado ao técnico de ID 3
curl -s -X POST "$BASE_URL/chamados" \
  -H "Content-Type: application/json" \
  -d '{"titulo":"Troca de monitor","descricao":"Tela piscando no setor comercial","tecnicoId":3}' | jq .

echo -e "\n--- [9/12] PATCH /chamados/1/status (Atualizar status do chamado 1 para EM_ANDAMENTO) ---"
// [FLUXO] Envia PATCH para alterar o status do chamado 1 e formata a resposta
curl -s -X PATCH "$BASE_URL/chamados/1/status" \
  -H "Content-Type: application/json" \
  -d '{"status":"EM_ANDAMENTO"}' | jq .

echo -e "\n--- [10/12] GET /chamados/99 (Teste de Recurso Inexistente - Status 404 Not Found) ---"
# [ERRO] Consulta ID 99 com -i para verificar a resposta de recurso inexistente (404)
curl -s -i -X GET "$BASE_URL/chamados/99"

echo -e "\n--- [11/12] DELETE /chamados/2 (Remover chamado ID 2) ---"
// [FLUXO] Envia DELETE para remover o chamado de ID 2 e formata a resposta
curl -s -X DELETE "$BASE_URL/chamados/2" | jq .

echo -e "\n--- [12/12] GET /chamados (Listagem final de chamados) ---"
// [FLUXO] Envia GET final em /chamados para conferir o estado atual
curl -s -X GET "$BASE_URL/chamados" | jq .

// [FLUXO] Imprime o encerramento da suíte e o caminho do ficheiro de log
echo -e "\n================================================================="
echo "   SUITE DE TESTES CONCLUIDA! LOG SALVO EM: $LOG_FILE           "
echo "================================================================="
