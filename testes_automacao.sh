#!/bin/bash

# [FLUXO] Define a URL base da API Binario Tech na porta 1025
BASE_URL="http://localhost:1025/api/v1"

echo "================================================================="
echo "   AUTOMACAO DE TESTES HTTP - SISTEMA DE CHAMADOS DE T.I."
echo "   DATA DE EXECUCAO: $(date)"
echo "================================================================="

echo ""
echo "--- [1/12] GET /tecnicos (Listar todos os tecnicos) ---"
# [FLUXO] Consulta todos os tecnicos cadastrados
curl -s "$BASE_URL/tecnicos" | jq .

echo ""
echo "--- [2/12] GET /tecnicos?especialidade=Redes (Filtrar por Query Param) ---"
# [FLUXO] Filtra tecnicos pela especialidade Redes
curl -s "$BASE_URL/tecnicos?especialidade=Redes" | jq .

echo ""
echo "--- [3/12] POST /tecnicos (Cadastrar novo tecnico - Status 201) ---"
# [FLUXO] Cria um novo tecnico valido
curl -s -X POST "$BASE_URL/tecnicos" \
  -H "Content-Type: application/json" \
  -d '{"nome": "Mariana Lima", "especialidade": "Hardware"}' | jq .

echo ""
echo "--- [4/12] POST /tecnicos (Teste de Validacao - Status 400 Bad Request) ---"
# [ERRO] Envia requisicao incompleta com -i para validar erro 400
curl -i -s -X POST "$BASE_URL/tecnicos" \
  -H "Content-Type: application/json" \
  -d '{"nome": "Tecnico Sem Especialidade"}'
echo ""

echo ""
echo "--- [5/12] PUT /tecnicos/1 (Substituir dados do tecnico ID 1) ---"
# [TRANSF] Atualiza registro completo do tecnico 1
curl -s -X PUT "$BASE_URL/tecnicos/1" \
  -H "Content-Type: application/json" \
  -d '{"nome": "Carlos Silva Santos", "especialidade": "Seguranca da Informacao"}' | jq .

echo ""
echo "--- [6/12] PATCH /tecnicos/2/especialidade (Atualizacao parcial da especialidade) ---"
# [TRANSF] Atualiza apenas a especialidade do tecnico 2
curl -s -X PATCH "$BASE_URL/tecnicos/2/especialidade" \
  -H "Content-Type: application/json" \
  -d '{"especialidade": "DevOps"}' | jq .

echo ""
echo "--- [7/12] GET /chamados?status=ABERTO (Filtrar chamados por status) ---"
# [FLUXO] Lista apenas chamados com status ABERTO
curl -s "$BASE_URL/chamados?status=ABERTO" | jq .

echo ""
echo "--- [8/12] POST /chamados (Abrir novo chamado vinculado ao tecnico 3) ---"
# [FLUXO] Registra novo chamado de T.I.
curl -s -X POST "$BASE_URL/chamados" \
  -H "Content-Type: application/json" \
  -d '{"titulo": "Troca de monitor", "descricao": "Tela piscando no setor comercial", "tecnicoId": 3}' | jq .

echo ""
echo "--- [9/12] PATCH /chamados/1/status (Atualizar status do chamado 1 para EM_ANDAMENTO) ---"
# [TRANSF] Altera situacao do chamado 1 para EM_ANDAMENTO
curl -s -X PATCH "$BASE_URL/chamados/1/status" \
  -H "Content-Type: application/json" \
  -d '{"status": "EM_ANDAMENTO"}' | jq .

<<<<<<< HEAD
echo ""
echo "--- [10/12] GET /chamados/99 (Teste de Recurso Inexistente - Status 404 Not Found) ---"
# [ERRO] Consulta ID 99 com -i para verificar a resposta de recurso inexistente (404)
curl -i -s "$BASE_URL/chamados/99"
echo ""
=======
echo -e "\n--- [10/12] GET /chamados/99 (Teste de Recurso Inexistente - Status 404 Not Found) ---"
# [ERRO] Consulta ID 99 com -i para verificar a resposta de recurso inexistente (404)
curl -s -i -X GET "$BASE_URL/chamados/99"
>>>>>>> b976f13b3bbb17410f0d7885af48e0b173018581

echo ""
echo "--- [11/12] GET /chamados (Listar todos os chamados atualizados) ---"
# [FLUXO] Verifica o estado atual da lista de chamados
curl -s "$BASE_URL/chamados" | jq .

echo ""
echo "--- [12/12] DELETE /chamados/2 (Remover chamado ID 2) ---"
# [FLUXO] Remove um chamado de teste
curl -i -s -X DELETE "$BASE_URL/chamados/2"
echo ""

echo "================================================================="
echo "   FIM DA EXECUCAO DOS TESTES AUTOMATIZADOS"
echo "================================================================="
