// [FLUXO] Importa o módulo Express para criar o servidor e gerenciar as rotas HTTP
const express = require('express');
const app = express();
const PORT = 1025;


// [FLUXO] Cria a instância principal da aplicação Express
const app = express();

// [FLUXO] Define a porta TCP onde a API vai escutar requisições
const PORT = 1025;

// [FLUXO] Middleware que interpreta o corpo (body) das requisições em formato JSON
app.use(express.json());


// Banco de dados em memoria
// [FLUXO] Array em memória com os técnicos inicias cadastrados
let tecnicos = [
    { id: 1, nome: "Carlos Silva", especialidade: "Redes" },
    { id: 2, nome: "Ana Souza", especialidade: "Sistemas" }
];

// [FLUXO] Array em memória com os chamados técnicos iniciais
let chamados = [
    { id: 1, titulo: "Sem acesso a internet", descricao: "PC do setor financeiro sem rede", status: "ABERTO", tecnicoId: 1 },
    { id: 2, titulo: "Impressora travada", descricao: "Impressora da recepcao nao imprime", status: "EM_ANDAMENTO", tecnicoId: 2 }
];

// [TRANSF] Contadores sequencias para gerar novos IDs de técnicos e chamados
let tecnicoIdCounter = 3;
let chamadoIdCounter = 3;

// ==========================================
// 1. ROTAS DO RECURSO: TECNICOS
// ==========================================

// GET /api/v1/tecnicos - Listar todos os tecnicos (Filtro por ?especialidade)
app.get('/api/v1/tecnicos', (req, res) => {

// [FLUXO] Lê o parâmetro opcional "especialidade" de query string (?especialidade=...)
   const { especialidade } = req.query;

// [TRANSF] Filtra os técnicos por especialidade sem diferenciar maiúscula de minúsculas
    if (especialidade) {
        const filtrados = tecnicos.filter(t => t.especialidade.toLowerCase() === especialidade.toLowerCase());

// [FLUXO] Retorna todos os técnicos cadastrados com status HTTP 200 (OK)
        return res.status(200).json(filtrados);
    }
    res.status(200).json(tecnicos);
});

// GET /api/v1/tecnicos/:id - Buscar tecnico por ID
app.get('/api/v1/tecnicos/:id', (req, res) => {

// [TRANSF] Converte o parâmetro de rota ":id" para número inteiro
    const id = parseInt(req.params.id);

// [TRANSF] Localiza o técnico que possui o ID informado
    const tecnico = tecnicos.find(t => t.id === id);

// [ERRO] Se não encontrar o técnico, retorna HTTP 404 (Not found)
    if (!tecnico) {
        return res.status(404).json({ erro: "Tecnico nao encontrado na base de dados." });
    }

// [FLUXO] Retorna o técnico encontrado com status HTTP 200 (OK)
    res.status(200).json(tecnico);
});

// POST /api/v1/tecnicos - Cadastrar novo tecnico
app.post('/api/v1/tecnicos', (req, res) => {
// [FLUXO] Extrai "nome" e "especialidade" do corpo da requisição JSON
    const { nome, especialidade } = req.body;

// [ERRO] Valida se "nome" e "especialidade" foram enviados; caso contrário retorna 400 (Bad Request)
    if (!nome || !especialidade) {
        return res.status(400).json({ erro: "Campos 'nome' e 'especialidade' sao obrigatorios." });
    }

// [TRANSF] Cria o novo objeto de técnico e incrementa o contador de ID
    const novoTecnico = {
        id: tecnicoIdCounter++,
        nome,
        especialidade
    };

// [FLUXO] Insere o novo técnico na base em memória e retorna HTTP 201 (Created)
    tecnicos.push(novoTecnico);
    res.status(201).json(novoTecnico);
});

// PUT /api/v1/tecnicos/:id - Substituir dados do tecnico (Substituicao total)
app.put('/api/v1/tecnicos/:id', (req, res) => {

// [TRANSF] Converte o ":id" da rota para inteiro
    const id = parseInt(req.params.id);
// [FLUXO] Extrai os campos enviados no corpo da requisição para substituição completa
    const { nome, especialidade } = req.body;
// [TRANSF] Busca o técnico correspondente ao ID
    const tecnico = tecnicos.find(t => t.id === id);

// [ERRO] Retorna HTTP 404 se o técnico não existir na base
    if (!tecnico) {
        return res.status(404).json({ erro: "Tecnico nao encontrado para substituicao." });
    }

// [ERRO] Exige todos os campos obrigatórios no PUT; se faltar algum, retorna 400
    if (!nome || !especialidade) {
        return res.status(400).json({ erro: "Todos os campos ('nome' e 'especialidade') sao obrigatorios no PUT." });
    }

// [TRANSF] Substitui os valores de nome e especialidade do técnico encontrado
    tecnico.nome = nome;
    tecnico.especialidade = especialidade;

// [FLUXO] Retorna mensagem de sucesso e os dados atualizados com status 200
    res.status(200).json({ mensagem: "Tecnico atualizado com sucesso!", tecnico });
});

// PATCH /api/v1/tecnicos/:id/especialidade - Atualizar especialidade (Atualizacao parcial)
app.patch('/api/v1/tecnicos/:id/especialidade', (req, res) => {
// [TRANSF] Converte o ":id" da rota para inteiro
    const id = parseInt(req.params.id);
// [FLUXO] Extrai o campo "especialidade" do corpo da requisição
    const { especialidade } = req.body;
// [TRANSF] Busca o técnico pelo ID
    const tecnico = tecnicos.find(t => t.id === id);

// [ERRO] Retorna HTTP 404 se o técnico não for encontrado
    if (!tecnico) {
        return res.status(404).json({ erro: "Tecnico nao encontrado." });
    }

// [ERRO] Valida se o campo "especialidade" foi informado; se não foi, retorna 400
    if (!especialidade) {
        return res.status(400).json({ erro: "O campo 'especialidade' e obrigatorio." });
    }

// [TRANSF] Atualiza parcialmente apenas a especialidade do técnico
tecnico.especialidade = especialidade;

// [FLUXO] Retorna mensagem de sucesso e o técnico atualizado com status 200
    res.status(200).json({ mensagem: "Especialidade atualizada com sucesso!", tecnico });
});

// DELETE /api/v1/tecnicos/:id - Remover tecnico
app.delete('/api/v1/tecnicos/:id', (req, res) => {
// [TRANSF] Converte o ":id" da rota para inteiro e localiza o índice no array
    const id = parseInt(req.params.id);
    const index = tecnicos.findIndex(t => t.id === id);

// [ERRO] Se o índice for -1, o técnico não existe; retorna HTTP 404
    if (index === -1) {
        return res.status(404).json({ erro: "Tecnico nao encontrado." });
    }

// [TRANSF] Remove 1 elemento na posição encontrada
    tecnicos.splice(index, 1);
// [FLUXO] Confirma a remoção com status HTTP 200
    res.status(200).json({ mensagem: `Tecnico ID ${id} removido com sucesso.` });
});

// ==========================================
// 2. ROTAS DO RECURSO: CHAMADOS
// ==========================================

// GET /api/v1/chamados - Listar chamados (Filtros por ?status e ?tecnicoId)
app.get('/api/v1/chamados', (req, res) => {
// [FLUXO] Lê os filtros opcionais "status" e "tecnicoId" da query string
    const { status, tecnicoId } = req.query;
// [TRANSF] Inicializa o resultado com todos os chamados para aplicar filtros em sequência
let resultado = chamados;
 
    if (status) {
// [TRANSF] Normaliza o status para maiúsculas e filtra os chamados correspondentes
        resultado = resultado.filter(c => c.status.toUpperCase() === status.toUpperCase());
    }

    if (tecnicoId) {
// [TRANSF] Converte "tecnicoId" para inteiro e filtra chamados atribuídos a esse técnico
        resultado = resultado.filter(c => c.tecnicoId === parseInt(tecnicoId));
    }

// [FLUXO] Retorna a lista final de chamados com status HTTP 200
    res.status(200).json(resultado);
});


// GET /api/v1/chamados/:id - Buscar chamado por ID
app.get('/api/v1/chamados/:id', (req, res) => {
// [TRANSF] Converte o ":id" da rota para inteiro e busca o chamado
    const id = parseInt(req.params.id);
    const chamado = chamados.find(c => c.id === id);

// [ERRO] Retorna HTTP 404 se o chamado não existir
    if (!chamado) {
        return res.status(404).json({ erro: "Chamado nao encontrado na base de dados." });
    }:

// [FLUXO] Retorna o chamado encontrado com status HTTP 200
    res.status(200).json(chamado);
});

// POST /api/v1/chamados - Abrir novo chamado
app.post('/api/v1/chamados', (req, res) => {
// [FLUXO] Extrai "titulo", "descricao" e "tecnicoId" do corpo da requisição
    const { titulo, descricao, tecnicoId } = req.body;

// [ERRO] Exige "titulo" e "descricao"; se algum faltar, retorna HTTP 400
    if (!titulo || !descricao) {
        return res.status(400).json({ erro: "Campos 'titulo' e 'descricao' sao obrigatorios." });
    }

// [ERRO] Se "tecnicoId" for informado, valida se o técnico existe; se não existir, retorna 400
    if (tecnicoId) {
        const tecnicoExiste = tecnicos.some(t => t.id === parseInt(tecnicoId));
        if (!tecnicoExiste) {
            return res.status(400).json({ erro: "Tecnico informado nao existe na base de dados." });
        }
    }

// [TRANSF] Monta o novo chamado com ID incremental, status "ABERTO" e tecnicoId normalizado
    const novoChamado = {
        id: chamadoIdCounter++,
        titulo,
        descricao,
        status: "ABERTO",
        tecnicoId: tecnicoId ? parseInt(tecnicoId) : null
    };

// [FLUXO] Adiciona o chamado na base em memória e retorna HTTP 201 (Created)
    chamados.push(novoChamado);
    res.status(201).json(novoChamado);
});

// PUT /api/v1/chamados/:id - Substituir dados do chamado (Substituicao total)
app.put('/api/v1/chamados/:id', (req, res) => {
// [TRANSF] Converte o ":id" da rota para inteiro
    const id = parseInt(req.params.id);
// [FLUXO] Extrai os campos para substituição completa do chamado
    const { titulo, descricao, status, tecnicoId } = req.body;
// [TRANSF] Localiza o chamado pelo ID
    const chamado = chamados.find(c => c.id === id);

// [ERRO] Retorna HTTP 404 se o chamado não existir
    if (!chamado) {
        return res.status(404).json({ erro: "Chamado nao encontrado." });
    }

// [ERRO] Exige "titulo", "descricao" e "status" no PUT; se faltar algum, retorna HTTP 400
    if (!titulo || !descricao || !status) {
        return res.status(400).json({ erro: "Campos 'titulo', 'descricao' e 'status' sao obrigatorios no PUT." });
    }

// [ERRO] Se "tecnicoId" for enviado, verifica se o técnico existe antes de associar
    if (tecnicoId) {
        const tecnicoExiste = tecnicos.some(t => t.id === parseInt(tecnicoId));
        if (!tecnicoExiste) {
            return res.status(400).json({ erro: "Tecnico informado nao existe." });
        }
    }

// [TRANSF] Substitui os campos do chamado, normaliza o status em maiúsculas e ajusta tecnicoId
    chamado.titulo = titulo;
    chamado.descricao = descricao;
    chamado.status = status.toUpperCase();
    chamado.tecnicoId = tecnicoId ? parseInt(tecnicoId) : null;

// [FLUXO] Retorna mensagem de sucesso e o chamado atualizado com status HTTP 200
    res.status(200).json({ mensagem: "Chamado atualizado completamente!", chamado });
});

// PATCH /api/v1/chamados/:id/status - Atualizar status do chamado (Atualizacao parcial)
app.patch('/api/v1/chamados/:id/status', (req, res) => {
// [TRANSF] Converte o ":id" da rota para inteiro
    const id = parseInt(req.params.id);
// [FLUXO] Extrai o novo "status" do corpo da requisição
    const { status } = req.body;
// [TRANSF] Busca o chamado pelo ID
    const chamado = chamados.find(c => c.id === id);

// [ERRO] Retorna HTTP 404 se o chamado não for encontrado
    if (!chamado) {
        return res.status(404).json({ erro: "Chamado nao encontrado." });
    }

// [ERRO] Exige o campo "status"; se não for informado, retorna HTTP 400
    if (!status) {
        return res.status(400).json({ erro: "O campo 'status' e obrigatorio." });
    }

// [TRANSF] Normaliza o novo status para maiúsculas e atualiza o chamado
chamado.status = status.toUpperCase();

// [FLUXO] Retorna mensagem de sucesso e o chamado atualizado com status HTTP 200
    res.status(200).json({ mensagem: "Status atualizado com sucesso!", chamado });
});

// DELETE /api/v1/chamados/:id - Remover chamado
app.delete('/api/v1/chamados/:id', (req, res) => {
// [TRANSF] Converte o ":id" da rota para inteiro e busca o índice do chamado
    const id = parseInt(req.params.id);
    const index = chamados.findIndex(c => c.id === id);

// [ERRO] Se o índice for -1, o chamado não existe; retorna HTTP 404
    if (index === -1) {
        return res.status(404).json({ erro: "Chamado nao encontrado." });
    }

// [TRANSF] Remove o chamado do array em memória
    chamados.splice(index, 1);
// [FLUXO] Retorna confirmação da remoção com status HTTP 200
    res.status(200).json({ mensagem: `Chamado ID ${id} removido com sucesso.` });
});

// Inicializacao do servidor
// [FLUXO] Inicia o servidor Express na porta definida e escreve a URL no console
app.listen(PORT, () => {
    console.log(`[Binario Tech] API de Chamados T.I. rodando em http://localhost:${PORT}`);
});

//[FLUXO] (Azul): Entradas de dados, requisições (req.body, req.query), leitura de arquivos/APIs.

//[TRANSF] (Verde): Regras de negócio, filtros (.filter(), .map()), normalização (toUpperCase()), parsing.

//[ERRO] (Vermelho): Validações críticas, exceções (400, 404, 500), pontos de falha ou try/catch.
