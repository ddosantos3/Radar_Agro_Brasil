# Radar Agro Brasil

Aplicacao em Python para acompanhamento nacional de culturas do agronegocio, com dashboard executivo, API para consultas analiticas e suporte a culturas padrao ou customizadas por ticker.

## Objetivo

Entregar uma plataforma que permita:

- acompanhar diferentes culturas com base em fontes publicas de mercado
- selecionar uma praca-base por UF em todo o territorio nacional
- visualizar preco interno estimado, variacoes e candlestick exploratorio
- ler custos, logistica, noticias e fatores sensiveis por contexto regional
- consultar um agente via API com contexto de mercado enriquecido
- cadastrar cultura customizada com nome, ticker, fator de saca e termos de noticia

## Arquitetura

- `app.py`: ponto de entrada do dashboard Streamlit
- `api.py`: ponto de entrada da API FastAPI
- `src/agro_dashboard/config.py`: catalogo nacional de culturas, UFs, pracas-base e funcoes de resolucao
- `src/agro_dashboard/data_sources.py`: integracao com Yahoo Finance e RSS do Google News
- `src/agro_dashboard/analytics.py`: resolucao de cultura/regiao, calculo de preco interno, custos e noticias
- `src/agro_dashboard/ui.py`: dashboard nacional com filtros por UF, praca e cultura customizada
- `src/agro_dashboard/agent_service.py`: integracao com OpenAI Agents SDK para suporte analitico
- `src/agro_dashboard/api.py`: contratos HTTP e endpoints da API
- `tests/test_analytics.py`: testes da camada analitica
- `tests/test_api.py`: testes da API

## Escopo Atual

### Cobertura geografica

- uma praca-base por UF para todo o Brasil
- leitura nacional orientada a contexto logistico e comercial regional

### Culturas padrao

- Milho
- Soja
- Trigo
- Cafe Arabica
- Algodao
- Acucar
- Boi Gordo
- Cacau
- Suco de Laranja
- Arroz

### Cultura customizada

O usuario pode informar:

- nome da cultura
- ticker de mercado de referencia
- fator de saca
- termos de noticia

## Fontes e premissas

### Dados em tempo quase real

- futuros agricolas e pecuarios via Yahoo Finance
- cambio USD/BRL via Yahoo Finance
- proxies de custos para frete, adubo, sementes e implementos

### Noticias

- RSS do Google News com queries dinamicas por cultura e estado

### Observacao importante

O preco interno em candlestick continua sendo uma estimativa direcional baseada em futuro internacional, cambio e basis parametrizado por praca. Ele ajuda na leitura operacional e comercial, mas nao substitui fechamento fisico oficial local.

## Requisitos

- Python 3.11+
- acesso a internet para atualizacao dos dados
- `OPENAI_API_KEY` configurada para usar a API do agente

## Instalacao

```bash
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
```

## Configuracao

Crie um arquivo `.env` na raiz do projeto:

```env
OPENAI_API_KEY=sua_chave_aqui
OPENAI_AGENT_MODEL=gpt-5.4
```

## Execucao

### Dashboard Streamlit

```bash
python -m streamlit run app.py
```

### API FastAPI

```bash
uvicorn api:app --reload
```

## Como rodar o codigo

### Ambiente local

1. Criar e ativar o ambiente virtual:

```bash
python -m venv .venv
.venv\Scripts\activate
```

No Linux:

```bash
python -m venv .venv
source .venv/bin/activate
```

2. Instalar dependencias:

```bash
pip install -r requirements.txt
```

3. Configurar o arquivo `.env` com sua `OPENAI_API_KEY`.

4. Rodar os testes:

```bash
python -m unittest discover -s tests
```

5. Subir o dashboard:

```bash
python -m streamlit run app.py
```

6. Ou subir a API:

```bash
uvicorn api:app --host 0.0.0.0 --port 8000
```

## Como subir em producao

### Checklist antes do deploy

- revisar o `.env` de producao
- garantir que `OPENAI_API_KEY` esteja configurada no servidor
- instalar dependencias do `requirements.txt`
- validar testes com `python -m unittest discover -s tests`

### Exemplo de deploy

1. Atualizar o codigo no servidor:

```bash
git pull origin main
```

2. Ativar o ambiente virtual:

No Windows:

```bash
.venv\Scripts\activate
```

No Linux:

```bash
source .venv/bin/activate
```

3. Atualizar dependencias:

```bash
pip install -r requirements.txt
```

4. Rodar testes:

```bash
python -m unittest discover -s tests
```

5. Subir a API em modo producao:

```bash
uvicorn api:app --host 0.0.0.0 --port 8000
```

6. Subir o dashboard em modo producao:

```bash
python -m streamlit run app.py --server.port 8501 --server.address 0.0.0.0
```

### Recomendacoes para producao

- usar um proxy reverso como Nginx ou Apache na frente da API e do Streamlit
- rodar `uvicorn` e `streamlit` como servicos do sistema
- separar variaveis sensiveis em secrets do ambiente, sem versionar chaves
- monitorar logs e configurar reinicio automatico em caso de falha

## Endpoints principais

- `GET /health`: status da API, culturas, UFs e pracas disponiveis
- `POST /api/v1/agent/query`: consulta analitica com suporte a cultura padrao ou customizada

### Exemplo de payload padrao

```json
{
  "message": "Quais fatores devo observar nesta semana para a soja?",
  "commodity_name": "Soja",
  "region_name": "MT - Sorriso",
  "model": "gpt-5.4"
}
```

### Exemplo de payload customizado

```json
{
  "message": "Como monitorar sorgo nesta praca?",
  "commodity_name": "Customizada",
  "region_name": "GO - Rio Verde",
  "custom_name": "Sorgo",
  "custom_ticker": "ZC=F",
  "custom_sack_factor": 25.4,
  "custom_news_terms": ["sorgo", "mercado de sorgo brasil"],
  "model": "gpt-5.4"
}
```

## Funcionalidades

- dashboard nacional por UF e praca-base
- catalogo multiculturas expandido
- modo de cultura customizada
- grafico candlestick do preco interno estimado
- painel de custos e pressao operacional
- noticias orientadas por cultura e regiao
- API com contexto de mercado para o agente
- interface dark glassmorphism com leitura executiva

## Testes

```bash
python -m unittest discover -s tests
```

## Limitacoes conhecidas

- parte dos indicadores usa proxies de mercado, nao preco fisico oficial local
- cotacoes gratuitas podem ter atraso
- a cultura customizada depende de um ticker valido na fonte utilizada
- a qualidade da resposta do agente depende da disponibilidade da OpenAI API

## Commit sugerido

- `feat: expandir radar agro para cobertura nacional e multiculturas`
