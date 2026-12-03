# 🛠️ API RESTful — Sistema de Chamados de T.I.

![Node.js](https://img.shields.io/badge/Node.js-v18%2B-339933?style=for-the-badge&logo=nodedotjs&logoColor=white)
![Express](https://img.shields.io/badge/Express.js-REST%20API-000000?style=for-the-badge&logo=express&logoColor=white)
![Status](https://img.shields.io/badge/Status-Em%20Desenvolvimento-2ea44f?style=for-the-badge)
![Tests](https://img.shields.io/badge/Testes%20E2E-12%20Cen%C3%A1rios%20Bash-blue?style=for-the-badge&logo=gnubash&logoColor=white)

API RESTful desenvolvida em **Node.js** e **Express** para o gerenciamento de técnicos de suporte e chamados de Tecnologia da Informação. O projeto implementa o ciclo completo de operações CRUD, filtragem dinâmica via Query Params, validação de integridade referencial entre entidades, tratamento semântico de códigos HTTP, roteiro prático para apresentação ao vivo, suíte de testes automatizados em Bash e um mini-pipeline ETL (Extract, Transform, Load) que exporta `dataset_analitico.csv` e gera o **Relatório Gerencial BINARIO TECH** com gráficos de barras em Bash puro.

---

## 📑 Índice

1. [Visão Geral e Arquitetura](#-1-visão-geral-e-arquitetura)
2. [Tecnologias e Estrutura do Projeto](#-2-tecnologias-e-estrutura-do-projeto)
3. [Como Executar o Projeto](#-3-como-executar-o-projeto)
4. [Modelo de Dados e Regras de Negócio](#-4-modelo-de-dados-e-regras-de-negócio)
5. [Documentação dos Endpoints](#-5-documentação-dos-endpoints)
6. [Padrão de Respostas e Códigos HTTP](#-6-padrão-de-respostas-e-códigos-http)
7. [Roteiro Prático de Apresentação (Comandos cURL)](#-7-roteiro-prático-de-apresentação-comandos-curl)
8. [Automação de Testes (Script Bash)](#-8-automação-de-testes-script-bash)
9. [Pipeline ETL e Relatório Gerencial](#-9-pipeline-etl-e-relatório-gerencial-exportar_datasetsh)
10. [Guia de Perguntas e Respostas (Arguição)](#-10-guia-de-perguntas-e-respostas-arguição)
11. [Melhorias Futuras e Roadmap](#-11-melhorias-futuras-e-roadmap)

---

## 🎯 1. Visão Geral e Arquitetura

O sistema foi projetado seguindo boas práticas de APIs RESTful, com separação clara de recursos (`/tecnicos` e `/chamados`), versionamento na URL (`/api/v1`) e respostas HTTP semanticamente consistentes. Foi estendido para **Data Science & Big Data** com extração, validação, exportação tabular em CSV e visualização analítica no terminal.

### ✨ Principais Funcionalidades

- 👨‍🔧 **Gestão de Técnicos:** cadastro, listagem completa, filtro por especialidade, consulta individual, substituição total (`PUT`), atualização parcial de especialidade (`PATCH`) e exclusão (`DELETE`).
- 🎫 **Gestão de Chamados:** abertura de chamados com status inicial padronizado (`ABERTO`), listagem geral, filtros por `status` e por `tecnicoId`, atualização completa (`PUT`), transição/atualização parcial de status (`PATCH`) e remoção (`DELETE`).
- 🔗 **Integridade Referencial:** impede a vinculação de um chamado a um `tecnicoId` inexistente na base de dados em memória.
- 🚦 **Tratamento Semântico de Status HTTP:** diferencia claramente falhas de validação/regra de negócio (`400 Bad Request`) de recursos inexistentes (`404 Not Found`).
- 🤖 **Testes Automatizados End-to-End:** script em Bash que executa 12 cenários sequenciais e gera log de evidências.
- 📊 **Mini-Pipeline ETL e Relatório Gerencial:** extrai dados de `/api/v1/chamados` e `/api/v1/tecnicos`, valida JSON com `jq empty`, exporta `dataset_analitico.csv` e exibe o Relatório Gerencial BINARIO TECH com gráficos de barras em Bash puro e legenda de domínio.

---

## 🧩 2. Tecnologias e Estrutura do Projeto

### 🛠️ Tecnologias Utilizadas

| Tecnologia | Função |
|---|---|
| 🟢 **Node.js** | Ambiente de execução JavaScript server-side |
| 🚂 **Express** | Framework web minimalista para roteamento, parsing JSON e middlewares |
| 🌐 **cURL** | Cliente de linha de comando para envio de requisições HTTP e inspeção de cabeçalhos/respostas |
| 🔍 **jq** | Processador, validador e formatador de JSON no terminal, além da conversão tabular para CSV (`@csv`) |
| 🐚 **Bash Script** | Automação de testes ponta a ponta (End-to-End), geração de logs, pipeline ETL e gráficos de barras coloridos no terminal |

### 📂 Estrutura de Arquivos

```text
sistema-chamados-ti/
├── server.js                  # 🚀 Código-fonte principal da API (rotas, regras e armazenamento em memória)
├── package.json               # 📦 Dependências, scripts e metadados do projeto Node.js
├── testes_automacao.sh        # 🧪 Script automatizado com 12 cenários de teste HTTP
├── exportar_dataset.sh        # 📊 Pipeline ETL em Bash que gera dataset_analitico.csv e relatório visual
├── dataset_analitico.csv      # 📈 Dataset tabular gerado automaticamente pelo exportar_dataset.sh
├── resultado_execucao.log     # 📝 Log gerado automaticamente após a execução dos testes
└── README.md                  # 📚 Documentação técnica do projeto
```

> ⚠️ **Nota sobre persistência:** para fins de demonstração, agilidade nos testes e facilidade de avaliação ao vivo, os dados são armazenados **em memória** (arrays JavaScript), reiniciando a cada restart do servidor.

---

## 🚀 3. Como Executar o Projeto

### 📋 Pré-requisitos

- Node.js (v18 ou superior)
- npm (instalado junto ao Node.js)
- cURL e jq instalados no ambiente Linux/macOS (ou WSL / Git Bash no Windows)

### ⚙️ Passo a Passo

**1.** Acesse a pasta do projeto e instale as dependências:

```bash
cd sistema-chamados-ti
npm install
```

**2.** Inicie o servidor na porta `1025`:

```bash
node server.js
```

Saída esperada no terminal:

```text
Servidor a rodar na porta 1025
```

**3.** Mantenha o terminal do servidor aberto e abra um **segundo terminal** para executar os comandos cURL, o script de testes automatizados ou o pipeline ETL.

---

## 📦 4. Modelo de Dados e Regras de Negócio

### 👨‍🔧 Entidade: Técnico

| Campo | Tipo | Descrição |
|---|---|---|
| `id` | number | Identificador único gerado automaticamente pela API |
| `nome` | string | Nome completo do técnico (**obrigatório**) |
| `especialidade` | string | Área de atuação técnica, ex.: `"Redes"`, `"Hardware"`, `"Infraestrutura"`, `"Seguranca da Informacao"` (**obrigatório**) |

### 🎫 Entidade: Chamado

| Campo | Tipo | Descrição |
|---|---|---|
| `id` | number | Identificador único gerado automaticamente pela API |
| `titulo` | string | Resumo do problema ou solicitação (**obrigatório**) |
| `descricao` | string | Detalhamento técnico do chamado (**obrigatório**) |
| `status` | string | Estado atual do atendimento. Valores previstos: `ABERTO`, `EM_ANDAMENTO`, `CONCLUIDO` (na criação via `POST`, assume o status inicial `ABERTO`) |
| `tecnicoId` | number | Identificador de um técnico existente na base (**obrigatório** e validado por integridade referencial) |

### 🔐 Regras de Validação Essenciais

- Campos obrigatórios ausentes ou inválidos em operações de criação/atualização retornam **`400 Bad Request`**.
- Ao abrir ou atualizar um chamado informando `tecnicoId`, a API verifica se o técnico existe; se não existir, retorna **`400 Bad Request`**.
- Requisições para um `:id` inexistente em rotas de consulta, atualização ou remoção retornam **`404 Not Found`**.

---

## 📡 5. Documentação dos Endpoints

Todas as rotas estão versionadas sob o prefixo `/api/v1` e operam com payload no formato `application/json`.

### 👨‍🔧 Módulo: Técnicos (`/api/v1/tecnicos`)

| Método | Endpoint | Descrição | Status Sucesso |
|---|---|---|---|
| `GET` | `/api/v1/tecnicos` | Lista todos os técnicos cadastrados | `200 OK` |
| `GET` | `/api/v1/tecnicos?especialidade=Redes` | Filtra técnicos por especialidade (Query Param) | `200 OK` |
| `GET` | `/api/v1/tecnicos/:id` | Busca um técnico específico pelo ID | `200 OK` |
| `POST` | `/api/v1/tecnicos` | Cadastra um novo técnico | `201 Created` |
| `PUT` | `/api/v1/tecnicos/:id` | Substitui todos os dados de um técnico | `200 OK` |
| `PATCH` | `/api/v1/tecnicos/:id/especialidade` | Atualiza parcialmente apenas a especialidade | `200 OK` |
| `DELETE` | `/api/v1/tecnicos/:id` | Remove um técnico da base | `200 OK` |

### 🎫 Módulo: Chamados (`/api/v1/chamados`)

| Método | Endpoint | Descrição | Status Sucesso |
|---|---|---|---|
| `GET` | `/api/v1/chamados` | Lista todos os chamados registrados | `200 OK` |
| `GET` | `/api/v1/chamados?status=ABERTO` | Filtra chamados por status (`ABERTO`, `EM_ANDAMENTO`, `CONCLUIDO`) | `200 OK` |
| `GET` | `/api/v1/chamados?tecnicoId=1` | Filtra chamados atribuídos a um técnico específico | `200 OK` |
| `GET` | `/api/v1/chamados/:id` | Busca um chamado específico pelo ID | `200 OK` |
| `POST` | `/api/v1/chamados` | Abre um novo chamado (status inicial: `ABERTO`) | `201 Created` |
| `PUT` | `/api/v1/chamados/:id` | Atualiza todos os dados de um chamado | `200 OK` |
| `PATCH` | `/api/v1/chamados/:id/status` | Atualiza parcialmente apenas o status do chamado | `200 OK` |
| `DELETE` | `/api/v1/chamados/:id` | Remove um chamado da base | `200 OK` |

---

## 🚦 6. Padrão de Respostas e Códigos HTTP

- ✅ **`200 OK`:** operação de consulta (`GET`), atualização completa (`PUT`), atualização parcial (`PATCH`) ou exclusão (`DELETE`) concluída com sucesso.
- 🆕 **`201 Created`:** novo recurso criado com sucesso no servidor (`POST`).
- ⚠️ **`400 Bad Request`:** erro de validação nos dados enviados pelo cliente (ex.: campo obrigatório ausente, payload inválido ou tentativa de vincular um chamado a um `tecnicoId` inexistente).
- 🔎 **`404 Not Found`:** a rota existe, mas o identificador (`:id`) solicitado não foi encontrado na base.

> 💡 **Nota técnica sobre o cURL:** utilizamos `-s` (silent) + `| jq .` para formatar o JSON nas operações de sucesso (200/201) e `-i -s` (sem `jq`) nos testes de erro (400/404) para exibir o cabeçalho HTTP bruto (`HTTP/1.1 400 Bad Request` / `HTTP/1.1 404 Not Found`) diretamente no terminal.

---

## 🎤 7. Roteiro Prático de Apresentação (Comandos cURL)

Siga esta **ordem exata** durante a demonstração ao vivo (Live Coding) para que os IDs (1 e 2) e os vínculos funcionem perfeitamente do início ao fim.

### 🔹 Etapa 1: Módulo de Técnicos

**1.1 Cadastrar os dois técnicos (`POST` — 201 Created)**

```bash
curl -s -X POST http://localhost:1025/api/v1/tecnicos \
  -H "Content-Type: application/json" \
  -d '{"nome": "Maria Eduarda Morelo", "especialidade": "Redes"}' | jq .

curl -s -X POST http://localhost:1025/api/v1/tecnicos \
  -H "Content-Type: application/json" \
  -d '{"nome": "Felipe Souza", "especialidade": "Hardware"}' | jq .
```

**1.2 Listar técnicos (`GET` — 200 OK)**

```bash
curl -s http://localhost:1025/api/v1/tecnicos | jq .
```

**1.3 Atualizar técnicos (`PUT` e `PATCH` — 200 OK)**

```bash
curl -s -X PUT http://localhost:1025/api/v1/tecnicos/2 \
  -H "Content-Type: application/json" \
  -d '{"nome": "Felipe Pereira Souza", "especialidade": "Infraestrutura"}' | jq .

curl -s -X PATCH http://localhost:1025/api/v1/tecnicos/1/especialidade \
  -H "Content-Type: application/json" \
  -d '{"especialidade": "Seguranca da Informacao"}' | jq .
```

### 🔹 Etapa 2: Módulo de Chamados

**2.1 Abrir os dois chamados (`POST` — 201 Created)**

```bash
curl -s -X POST http://localhost:1025/api/v1/chamados \
  -H "Content-Type: application/json" \
  -d '{"titulo": "Queda de rede no setor B", "descricao": "Switch sem conectividade", "tecnicoId": 1}' | jq .

curl -s -X POST http://localhost:1025/api/v1/chamados \
  -H "Content-Type: application/json" \
  -d '{"titulo": "Troca de SSD", "descricao": "Estacao de trabalho lenta", "tecnicoId": 2}' | jq .
```

**2.2 Listar chamados (`GET` — 200 OK)**

```bash
curl -s http://localhost:1025/api/v1/chamados | jq .
```

**2.3 Atualizar chamados (`PUT` e `PATCH` — 200 OK)**

```bash
curl -s -X PUT http://localhost:1025/api/v1/chamados/2 \
  -H "Content-Type: application/json" \
  -d '{"titulo": "Troca de SSD NVMe", "descricao": "Instalacao de SSD 1TB concluida", "status": "EM_ANDAMENTO", "tecnicoId": 2}' | jq .

curl -s -X PATCH http://localhost:1025/api/v1/chamados/1/status \
  -H "Content-Type: application/json" \
  -d '{"status": "CONCLUIDO"}' | jq .
```

### 🔹 Etapa 3: Validação de Erros (400 e 404)

**3.1 Erro `400 Bad Request` (um de técnico e um de chamado)**

```bash
curl -i -s -X POST http://localhost:1025/api/v1/tecnicos \
  -H "Content-Type: application/json" \
  -d '{"nome": "Tecnico Incompleto"}'

curl -i -s -X POST http://localhost:1025/api/v1/chamados \
  -H "Content-Type: application/json" \
  -d '{"titulo": "Erro", "descricao": "Teste de validacao", "tecnicoId": 999}'
```

**3.2 Erro `404 Not Found` (um de técnico e um de chamado)**

```bash
curl -i -s http://localhost:1025/api/v1/tecnicos/999
curl -i -s http://localhost:1025/api/v1/chamados/999
```

### 🔹 Etapa 4: Remoção de Registros (`DELETE` — 200 OK)

**4.1 Apagar um chamado e um técnico**

```bash
curl -s -X DELETE http://localhost:1025/api/v1/chamados/2 | jq .
curl -s -X DELETE http://localhost:1025/api/v1/tecnicos/2 | jq .
```

---

## 🧪 8. Automação de Testes (Script Bash)

Para evitar testes manuais repetitivos e garantir que nenhuma alteração quebre funcionalidades existentes (teste de regressão), foi desenvolvido o script `testes_automacao.sh`.

- ⚡ **Execução única:** roda todos os 12 cenários sequencialmente em menos de 1 segundo.
- 🔄 **Fluxo integrado:** cria registros dinâmicos e já vincula chamados a eles na etapa seguinte.
- 🗂️ **Evidência:** salva toda a saída formatada no arquivo `resultado_execucao.log`.

```bash
chmod +x testes_automacao.sh
./testes_automacao.sh
```

Para inspecionar o log gerado após a execução:

```bash
cat resultado_execucao.log
```

### 🔍 Auditoria de Falhas nos Logs

Para auditar ocorrências de falhas ou erros (400, 404 ou erro) no log gerado pelos testes:

```bash
grep -E "400|404|erro" resultado_execucao.log | wc -l
```

---

## 📊 9. Pipeline ETL e Relatório Gerencial (`exportar_dataset.sh`)

O script `exportar_dataset.sh` implementa um mini-pipeline ETL (Extract → Transform → Load) em Bash consumindo a API em `http://localhost:1025` e gerando o **Relatório Gerencial BINARIO TECH** diretamente no terminal, organizado com comentários nos padrões `[FLUXO]`, `[ERRO]` e `[TRANSF]`.

### ⚙️ O que o `exportar_dataset.sh` faz

- **`[FLUXO]` Extração (Extract):** consulta `http://localhost:1025/api/v1/chamados` e `http://localhost:1025/api/v1/tecnicos` via `curl -s`.
- **`[ERRO]` Validação da resposta:** verifica se a resposta de chamados está vazia ou `[]` e valida se o JSON é válido com `jq empty` antes de prosseguir.
- **`[TRANSF]` Transformação e carga (Transform & Load):** converte os chamados para CSV em `dataset_analitico.csv` com as colunas `ID`, `TITULO`, `DESCRICAO`, `STATUS` e `TECNICO_ID` (usando `"N/A"` quando não houver técnico vinculado) via `jq -r` e `@csv`.

### 📈 Relatório Gerencial BINARIO TECH (gráficos em Bash puro)

Renderiza o cabeçalho com a URL de origem e o arquivo CSV exportado, dois gráficos de barras horizontais proporcionais com cores ANSI e percentuais, e a legenda explicativa do domínio de T.I.:

- **Situação dos chamados de T.I.:** mapeia `ABERTO` (Aguardando Atendimento, 🔴 vermelho), `EM_ANDAMENTO` (Em Atendimento, 🟡 amarelo) e `CONCLUIDO` (Finalizado, 🟢 verde).
- **Carga de trabalho por técnico de T.I.:** cruza o `tecnicoId` do CSV com os dados de `/api/v1/tecnicos` via `jq` para exibir o nome do técnico responsável (com fallback para `Sem Tecnico Atribuido` ou `Tecnico ID <id>`) e barras em 🔵 azul.
- **Legenda:** exibe a referência visual de cores para cada status e para os chamados alocados por técnico de suporte.

### ▶️ Como Executar

```bash
chmod +x exportar_dataset.sh
./exportar_dataset.sh
```

Após a execução, o arquivo `dataset_analitico.csv` fica disponível na raiz do projeto com os registros exportados.

---

## 🧠 10. Guia de Perguntas e Respostas (Arguição)

### 🎓 Perguntas Frequentes da Banca

**Qual a diferença entre PUT e PATCH?**
O `PUT` exige o envio do objeto completo para substituir o registro inteiro; caso falte algum campo, retorna 400. O `PATCH` faz uma alteração parcial, modificando apenas um atributo específico (ex.: `status` ou `especialidade`).

**Por que retornar 400 para dados inválidos e 404 para ID inexistente?**
O `400 Bad Request` indica erro na regra de negócio ou payload malformado enviado pelo cliente. O `404 Not Found` indica que a requisição é válida, mas o recurso solicitado não existe na base.

**Por que usar `parseInt(req.params.id)`?**
Porque parâmetros de URL no Express chegam como string (`"1"`), enquanto os IDs armazenados em memória são number (`1`). Sem a conversão, a comparação estrita (`===`) falharia sempre.

**Qual a diferença entre `req.params` e `req.query`?**
`req.params` identifica um recurso específico obrigatório na rota (`/tecnicos/:id`), enquanto `req.query` aplica filtros opcionais na listagem (`?status=ABERTO`).

**Por que versionar as rotas com `/api/v1/`?**
Permite evoluir a API no futuro (criando uma `/api/v2/`) sem quebrar a compatibilidade com sistemas clientes que ainda consomem a versão v1.

### ⚔️ Perguntas Estratégicas para Fazer a Outros Grupos

- "No projeto de vocês, se alguém tentar cadastrar um registro vinculado a um ID pai inexistente, a API barra com status 400 ou aceita o vínculo?"
- "Vocês implementaram atualização parcial com PATCH ou toda alteração exige reenviar o objeto completo via PUT?"
- "Na rota DELETE, vocês optaram por retornar status 200 com um JSON de confirmação ou 204 No Content sem corpo?"
- "A rota de listagem (GET) de vocês suporta combinar múltiplos Query Params na mesma requisição?"

---

## 🗺️ 11. Melhorias Futuras e Roadmap

- 🗄️ Integração com banco de dados relacional (como PostgreSQL ou SQLite) ou ORM/Query Builder para persistência definitiva.
- 🛡️ Adição de middlewares globais de validação de schema (ex.: Zod ou Joi) e tratamento centralizado de erros.
- 📄 Documentação interativa com OpenAPI / Swagger UI.
- 🔐 Autenticação e controle de permissões (ex.: JWT / Role-Based Access Control).
