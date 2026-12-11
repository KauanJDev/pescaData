# PescaData

API REST para consulta e análise de dados abertos da pesca e aquicultura do Ceará, desenvolvida para o Trabalho Prático 3 da disciplina QXD0099 — Desenvolvimento de Software para Persistência, da Universidade Federal do Ceará (UFC), Campus Quixadá.

## 1. Fonte dos dados

Os dados são provenientes do [Ministério da Pesca e Aquicultura (MPA), no Portal Brasileiro de Dados Abertos](https://dados.gov.br/dados/organizacoes/visualizar/ministerio-da-pesca-e-aquicultura).

Foram selecionados registros referentes ao Ceará, distribuídos em seis arquivos CSV na pasta `data/`: pescadores, embarcações, aquicultores, armadores, empresas pesqueiras e declarações de estoque de lagosta. A seleção permite analisar a atividade pesqueira por município, perfil profissional, características das embarcações e produção aquícola.

## 2. Tecnologias

- **Python:** linguagem de desenvolvimento.
- **FastAPI:** implementação da API REST e documentação interativa.
- **MongoDB e PyMongo:** armazenamento e manipulação dos documentos.
- **Pydantic:** validação das entradas.
- **Uvicorn:** servidor ASGI.
- **python-dotenv:** carregamento das variáveis de ambiente.

## 3. Modelagem do banco de dados

### Coleções e atributos

A tabela descreve os dados de origem. Os schemas Pydantic utilizam nomes normalizados em `snake_case`, enquanto o importador atual mantém os cabeçalhos dos CSVs. Cada documento possui também um `_id`, identificador utilizado nas operações individuais e em lote.

| Coleção importada | Descrição e atributos dos dados de origem |
| --- | --- |
| `pescadores` | CPF e nome mascarados na base de origem, ano de nascimento, escolaridade, alfabetização, sexo, categoria, forma de atuação, UF, município, código IBGE e nome da UF. |
| `embarcacoes` | Nome, inscrição no RGP, inscrição na Marinha, arqueação bruta (AB), comprimento, propulsão, potência (HP), capacidade do porão, volume do tanque, tripulação, número de covos, status, UF, número da frota, código IN, petrecho e ano de construção. |
| `aquicultores` | Nome ou razão social, número no RGP, sistema de cultivo, tipo de atividade, cidade/UF, UF, tipo de registro e gênero. |
| `armadores` | Nome ou razão social, vínculo com o RGP, número no RGP, cidade, UF e tipo de pessoa. |
| `empresas` | Nome ou razão social, vínculo com o RGP, número no RGP, cidade, UF e tipo de pessoa. |
| `estoques` | Data de envio, tipo de pessoa, estado, município, local e modo de armazenamento; peso (kg) e quantidade (unidades) de lagosta vermelha, verde e pintada, nas formas inteira e cauda. |

Os municípios são recuperados da coleção `pescadores`, por agrupamento de município e código IBGE. O modelo `MunicipioSchema` também prevê uma representação independente com código IBGE, nome, UF e nome da UF, mas o importador atual não cria essa coleção auxiliar.

### Relacionamentos e justificativa

- **1:1 — Embedding:** o schema de embarcação prevê um subdocumento `caracteristicas` para reunir as especificações técnicas de uma embarcação.
- **1:N — Embedding:** o schema de estoque de lagosta prevê um array `especies`, contendo subdocumentos com peso e quantidade de lagostas inteiras e em cauda.
- **1:N — Referências por atributos:** um município pode estar associado a vários pescadores, aquicultores, armadores, empresas e registros de estoque. O resumo municipal utiliza `$lookup` para combinar essas informações pelo código IBGE ou nome do município, conforme os atributos disponíveis.

A incorporação de documentos foi prevista para informações dependentes que normalmente são consultadas juntas. As referências por atributos permitem manter as bases independentes e cruzá-las durante a consulta. O diagrama abaixo representa a modelagem proposta; os CSVs importados diretamente permanecem em formato plano.

![Diagrama de modelagem](docs/modelo-ER.png)

## 4. Organização do projeto

```text
pescaData/
├── app/
│   ├── db/
│   │   └── database.py       # Conexão e definição dos índices
│   ├── routers/             # Endpoints e operações no MongoDB
│   ├── schemas/             # Modelos Pydantic
│   ├── config.py            # Variáveis de ambiente
│   └── main.py              # Inicialização da API e tratamento de erros
├── data/                    # Arquivos CSV do Ceará
├── docs/
│   └── modelo-ER.png        # Diagrama da modelagem
├── scripts/
│   ├── filtrar_texto.py
│   ├── importar_dados.py
│   ├── serializar_documento.py
│   └── validar_id.py
├── .envexample
├── requirements.txt
└── README.md
```

## 5. Instalação e execução

### Pré-requisitos

Python 3.10 ou superior (em versão compatível com as dependências fixadas em `requirements.txt`), MongoDB em execução e Git.

Clone o repositório:

```bash
git clone https://github.com/KauanJDev/pescaData.git
cd pescaData
python -m venv venv
```

Ative o ambiente virtual no Windows (PowerShell):

```powershell
.\venv\Scripts\Activate.ps1
```

No Linux ou macOS:

```bash
source venv/bin/activate
```

Instale as dependências:

```bash
python -m pip install -r requirements.txt
```

### Configuração do MongoDB

Crie um arquivo `.env` na raiz do projeto, tomando como referência `.envexample` (nome atual do arquivo no repositório):

```env
MONGO_URI=mongodb://localhost:27017
MONGO_DATABASE=pesca_data
```

Para uma instalação remota, substitua a URI pela configuração do seu servidor MongoDB. Não versione credenciais reais.

### Importação dos dados

Com o MongoDB em execução, utilize:

```bash
python -m scripts.importar_dados
```

O importador lê os CSVs da pasta `data/`, utiliza `insert_many()` em lotes de 1.000 documentos e ignora coleções que já possuem registros.

Para importar apenas uma coleção:

```bash
python -m scripts.importar_dados --colecao pescadores
```

Para personalizar o diretório ou o tamanho dos lotes:

```bash
python -m scripts.importar_dados --pasta data --lote 500
```

**Atenção:** a importação direta com `csv.DictReader` mantém os cabeçalhos originais e os valores como strings. Filtros numéricos, datas, relacionamentos e agregações que esperam campos normalizados exigem uma preparação compatível dos documentos. O resumo municipal atual, por exemplo, espera `Código IBGE` como inteiro. Utilize uma base de testes para validar a importação antes de alterar dados existentes.

### Inicialização da API

```bash
python -m uvicorn app.main:app --reload
```

- API: <http://127.0.0.1:8000/>
- Swagger UI: <http://127.0.0.1:8000/docs>
- ReDoc: <http://127.0.0.1:8000/redoc>
- Verificação da conexão: <http://127.0.0.1:8000/health>

## 6. Endpoints

### Consultas e CRUD

| Método | Rota | Descrição |
| --- | --- | --- |
| GET | `/` | Informações da API |
| GET | `/health` | Verificar conexão com MongoDB |
| GET | `/pescadores` | Listar pescadores |
| POST | `/pescadores` | Cadastrar pescador |
| GET | `/pescadores/{id}` | Consultar pescador |
| PATCH | `/pescadores/{id}` | Atualizar pescador |
| DELETE | `/pescadores/{id}` | Excluir pescador |
| GET | `/aquicultores` | Listar aquicultores |
| POST | `/aquicultores` | Cadastrar aquicultor |
| GET | `/aquicultores/{id}` | Consultar aquicultor |
| PATCH | `/aquicultores/{id}` | Atualizar aquicultor |
| DELETE | `/aquicultores/{id}` | Excluir aquicultor |
| PATCH | `/aquicultores/lote` | Atualizar aquicultores em lote |
| DELETE | `/aquicultores/lote` | Excluir aquicultores em lote |
| GET | `/embarcacoes` | Listar embarcações |
| GET | `/armadores` | Listar armadores |
| GET | `/empresas_pesqueiras` | Listar empresas pesqueiras |
| GET | `/estoques-lagosta` | Listar registros de estoque |
| POST | `/estoques-lagosta` | Cadastrar declaração de estoque |
| GET | `/estoques-lagosta/{id}` | Consultar declaração |
| PUT | `/estoques-lagosta/{id}` | Atualizar declaração |
| DELETE | `/estoques-lagosta/{id}` | Excluir declaração |
| GET | `/municipios` | Listar municípios presentes nos registros de pescadores |
| GET | `/municipios/{codigo_ibge}/resumo` | Cruzar dados de um município com `$lookup` |

### Consultas estatísticas

| Método | Rota | Descrição |
| --- | --- | --- |
| GET | `/pescadores/estatisticas/pescadores_por_municipio` | Contagem por município |
| GET | `/pescadores/estatisticas/pescadores_por_categoria` | Contagem por categoria |
| GET | `/pescadores/estatisticas/pescadores_por_sexo` | Contagem por sexo |
| GET | `/pescadores/estatisticas/pescadores_por_escolaridade` | Contagem por escolaridade |
| GET | `/embarcacoesestatisticas/media_potencia` | Média de potência das embarcações |
| GET | `/embarcacoesestatisticas/media_comprimento` | Média de comprimento |
| GET | `/embarcacoesestatisticas/media_tripulacao` | Média de tripulação |
| GET | `/estatisticas/estoques-lagosta` | Somas e médias de peso e unidades por espécie |

> As três rotas de médias de embarcações estão registradas sem a barra entre o prefixo e `estatisticas` no código atual. Após corrigir os decoradores, os caminhos serão `/embarcacoes/estatisticas/...`. Consulte o Swagger para verificar os caminhos disponíveis.

## 7. Exemplos de utilização

Os exemplos de resposta abaixo são ilustrativos, salvo as contagens de arquivos CSV indicadas na seção 8. Os resultados da API variam conforme o conteúdo e os tipos dos documentos no MongoDB.

### Verificar a conexão

```http
GET /health
```

Resposta esperada (HTTP 200):

```json
{
  "status": "ok",
  "mongodb": "conectado"
}
```

### Filtrar e paginar pescadores

```http
GET /pescadores?municipio=Fortaleza&categoria=ARTESANAL&pagina=1&limite=20&ordenar_por=ano_nascimento&ordem=asc
```

Os parâmetros `pagina` e `limite` controlam a paginação, enquanto `ordenar_por` e `ordem` definem a ordenação. O retorno possui `total`, `pagina`, `limite`, `total_paginas` e `dados`. Os campos consultados precisam corresponder aos armazenados no banco.

### Cadastrar um aquicultor

```http
POST /aquicultores
```

Corpo da requisição:

```json
{
  "sistema_cultivo": "Extensivo",
  "tipo_atividade": "Piscicultura",
  "municipio": "Quixadá",
  "uf": "CE",
  "tipo_registro": "Registro",
  "genero": "Outros"
}
```

Resposta esperada: HTTP 201, com o documento cadastrado e seu `_id`. Utilize esse identificador para as operações de consulta, atualização e exclusão.

### Atualização em lote

```http
PATCH /aquicultores/lote
```

```json
{
  "ids": ["6755af31e7b432b0cc129456", "6755af31e7b432b0cc129457"],
  "dados": {"sistema_cultivo": "Intensivo"}
}
```

Exemplo de resposta quando os dois documentos existem e são modificados:

```json
{
  "mensagem": "Atualizacao em lote realizada",
  "encontrados": 2,
  "atualizados": 2
}
```

### Exclusão em lote

```http
DELETE /aquicultores/lote
```

```json
{
  "ids": ["6755af31e7b432b0cc129456", "6755af31e7b432b0cc129457"]
}
```

Exemplo de resposta:

```json
{
  "mensagem": "Exclusao em lote realizada",
  "excluidos": 2
}
```

As operações em lote recebem de 1 a 100 identificadores e utilizam `$in`, `update_many()` e `delete_many()`. Os IDs dos exemplos são fictícios; substitua-os por IDs reais de registros de teste. A atualização aplica os mesmos valores a todos os documentos selecionados.

### Consultar estoques por período

```http
GET /estoques-lagosta?data_inicio=2023-01-01T00:00:00&data_fim=2023-12-31T23:59:59&limite=10
```

A consulta utiliza `$gte` e `$lte` sobre `data_envio`, que deve estar armazenado como data BSON na coleção consultada pelo router (`estoques_lagosta`).

### Resumo de um município

```http
GET /municipios/2306603/resumo?limit=2
```

O pipeline parte da coleção `pescadores`, seleciona o código IBGE, utiliza `$lookup` para consultar as outras coleções e retorna os totais e uma amostra dos registros relacionados.

Exemplo ilustrativo (somente o trecho de totais da resposta):

```json
{
  "totais": {
    "pescadores": 100,
    "aquicultores": 10,
    "armadores": 3,
    "empresas_pesqueiras": 2,
    "estoques_lagosta": 0
  }
}
```

### Estatísticas

```http
GET /pescadores/estatisticas/pescadores_por_municipio?limit=5&decrescente=true
```

Exemplo ilustrativo de resultado:

```json
[
  {"Municipio": "FORTALEZA", "qtd_pescadores": 100},
  {"Municipio": "QUIXADA", "qtd_pescadores": 50}
]
```

## 8. Análise dos dados

As consultas estatísticas disponibilizam contagens, médias e somas, permitindo a geração de relatórios sobre a distribuição dos pescadores, características das embarcações e estoques de lagosta.

Contagem de registros nos cinco arquivos abaixo, obtida diretamente dos CSVs versionados (sem incluir o cabeçalho):

| Base | Registros |
| --- | ---: |
| Embarcações | 3.096 |
| Aquicultores | 1.695 |
| Armadores | 246 |
| Empresas pesqueiras | 79 |
| Estoques de lagosta | 191 |

Esses valores descrevem os arquivos de origem, não necessariamente o conteúdo atual do MongoDB após operações de CRUD. Por exemplo, uma importação completa de armadores em uma coleção vazia deve disponibilizar 246 registros em uma listagem sem filtros.

## 9. Recursos de persistência e tratamento de erros

O projeto utiliza `insert_one`, `insert_many`, `find`, `find_one`, `update_one`, `update_many`, `delete_one`, `delete_many` e `find_one_and_update`. As consultas exploram `$regex`, `$gte`, `$lte`, `$in`, `$and`, `$or`, `$set`, `sort`, `skip` e `limit`. As agregações utilizam estágios como `$match`, `$group`, `$sort`, `$project`, `$unwind` e `$lookup`.

A função `criar_indices()` em `app/db/database.py` define índices simples e compostos para consultas relevantes. Sua execução e a correspondência dos índices com os campos persistidos devem ser verificadas no ambiente utilizado.

A aplicação possui logs de inicialização, encerramento, importação e falhas de banco, além de validação dos identificadores `ObjectId` e das entradas com Pydantic.

| HTTP | Significado |
| --- | --- |
| 200 | Consulta ou operação com resposta realizada |
| 201 | Documento criado |
| 204 | Documento excluído sem corpo de resposta |
| 400 | Identificador inválido ou solicitação inconsistente |
| 404 | Registro não encontrado |
| 409 | Registro duplicado |
| 422 | Erro de validação dos parâmetros ou do corpo |
| 500 | Erro interno no banco |
| 503 | Banco indisponível |

## 10. Observações sobre a versão atual

- O importador utiliza `empresas` e `estoques`; o router de estoque e parte dos índices utilizam `estoques_lagosta` e `empresas_pesqueiras`. O resumo municipal já utiliza as coleções do importador. É necessário manter nomes e tipos compatíveis para que todas as consultas retornem os dados esperados.
- Os documentos criados pela API usam atributos normalizados, enquanto as estatísticas e relacionamentos municipais utilizam, em parte, cabeçalhos originais dos CSVs. Os resultados podem não incluir registros de ambas as estruturas.
- A modelagem incorporada está prevista nos schemas, mas não é produzida pelo importador direto. Armadores e empresas possuem seis atributos de origem, além de `_id`; o requisito de oito atributos por coleção precisa ser conferido na base final.
- O arquivo de exemplo de configuração está nomeado `.envexample`; o enunciado solicita `.env.example`. Os índices precisam ser efetivamente criados no banco, e os resultados dos endpoints devem ser validados pelo Swagger.

Projeto acadêmico destinado à exploração dos recursos de persistência e consulta do MongoDB. Utilize registros fictícios para testar operações de escrita e exclusão, e preserve o mascaramento dos dados pessoais da fonte.
