# Desenvolva Sistemas Multi-Agentes com CrewAI

Repositorio de codigo do curso de sistemas multi-agentes com CrewAI.
3 Learning Blocks cobrindo fundamentos, crews avancadas e flows de producao.

---

## Estrutura

```
crewai-course/
├── config.py                          # Configuracao de LLM (OpenRouter, OpenAI, Anthropic, etc.)
├── requirements.txt                   # Dependencias do projeto
├── .env.example                       # Template de variaveis de ambiente
│
├── tools/
│   ├── __init__.py
│   └── custom_tools.py                # Tools compartilhadas entre LBs (pesquisa, score, noticias, relatorio)
│
├── knowledge/
│   └── estrategia_empresa.txt         # Documento de estrategia interna (usado por LB2 e LB3)
│
├── lb1_fundamentos/
│   ├── __init__.py
│   ├── 01_crew_minima.py              # Crew basica: 2 agentes, sequential, primeira execucao
│   └── 02_sequential_vs_hierarchical.py  # Comparacao: sequential vs hierarchical (--modo)
│
├── lb2_crews_avancadas/
│   ├── __init__.py
│   ├── tools_lb2.py                   # Tools dedicadas do LB2 (5 tools: @tool + BaseTool + MCP)
│   ├── 01_crew_com_tools.py           # Crew com tools reais: pesquisa, score, relatorio
│   ├── 02_task_chains.py              # Task chains com context explicito + Reviewer scorecard
│   ├── 03_tools_showcase.py           # 3 padroes de tools: @tool, BaseTool, MCP simulado
│   └── 04_memory_knowledge.py         # Memory + Knowledge Source: 3 modos comparativos (--modo)
│
├── lb3_flows_producao/
│   ├── __init__.py
│   ├── 01_flow_basico.py              # Flow com @start, @listen, @router: triagem por score
│   ├── 02_flow_com_crews.py           # Flow orquestrando 3 Crews: Pesquisa, Analise, Briefing
│   └── 03_flow_producao.py            # Flow de producao: retry, guardrails, logging, dashboard
│
└── outputs/                           # Outputs gerados pelas execucoes (nao versionado)
```

---

## Requisitos

- Python 3.10+
- Chave de API de um provedor de LLM (OpenRouter, OpenAI, Anthropic ou Groq)

---

## Setup

```bash
# Clonar e entrar no diretorio
git clone <url-do-repo>
cd crewai-course

# Ambiente virtual
python -m venv .venv
source .venv/bin/activate

# Dependencias
pip install -r requirements.txt

# Configurar API key
cp .env.example .env
# Editar .env com sua chave
```

### Configuracao de LLM

O arquivo `config.py` suporta multiplos provedores. Edite conforme necessidade:

- OpenRouter (padrao): `OPENROUTER_API_KEY` no `.env`
- OpenAI: `OPENAI_API_KEY` no `.env`, alterar modelo em `config.py`
- Anthropic: `ANTHROPIC_API_KEY`, modelo `claude-sonnet-4-20250514`
- Groq: `GROQ_API_KEY`, modelo `llama-3.3-70b-versatile`
- Ollama (local): sem API key, modelo `ollama/llama3.1`

---

## Como usar

Cada demo e um script Python independente. Rode da raiz do repositorio:

```bash
# LB1
python lb1_fundamentos/01_crew_minima.py
python lb1_fundamentos/02_sequential_vs_hierarchical.py --modo sequential

# LB2
python lb2_crews_avancadas/01_crew_com_tools.py
python lb2_crews_avancadas/04_memory_knowledge.py --modo com_knowledge

# LB3
python lb3_flows_producao/01_flow_basico.py --empresa TechNova AI
python lb3_flows_producao/03_flow_producao.py --simular-falha
```

Outputs sao salvos em `outputs/`.

---

## Progressao do curso

| LB | Slide | Demo | Conceitos |
|----|-------|------|-----------|
| 1 | 12 | 01_crew_minima.py | Agent (role, goal, backstory), Task (expected_output), Crew, Process.sequential |
| 1 | 15 | 02_sequential_vs_hierarchical.py | Process.sequential vs Process.hierarchical, manager_agent, comparacao de tokens |
| 2 | 7 | 01_crew_com_tools.py | Tools integradas a agentes, @tool decorator, Crew com tools reais |
| 2 | 13 | 02_task_chains.py | Task chains, context=[] explicito, Reviewer com scorecard, QA automatizado |
| 2 | 20 | 03_tools_showcase.py | 3 padroes de tools (@tool, BaseTool, MCP), principio do menor privilegio |
| 2 | 25 | 04_memory_knowledge.py | memory=True, entity memory, Knowledge Source, TextFileKnowledgeSource |
| 3 | 10 | 01_flow_basico.py | Flow, @start, @listen, @router, State Pydantic, branching condicional |
| 3 | 15 | 02_flow_com_crews.py | Flow orquestrando Crews, state compartilhado, Knowledge Source em Flow, metricas |
| 3 | 22 | 03_flow_producao.py | Retry com backoff, guardrails, logging estruturado, dashboard de metricas, fallback |

---

## Cenario narrativo

Todos os demos usam o mesmo cenario: sistema de inteligencia competitiva.

- LB1: Crew basica pesquisando concorrentes
- LB2: Crews com tools reais, memory e knowledge — analise estrategica
- LB3: Flows orquestrando Crews com robustez de producao

Empresas ficticias usadas: TechNova AI, DataPulse, AgentForge.
Documento de estrategia interna: `knowledge/estrategia_empresa.txt`.

---

## Referencias

- CrewAI: https://docs.crewai.com
- CrewAI Flows: https://docs.crewai.com/concepts/flows
- Pydantic: https://docs.pydantic.dev
- OpenRouter: https://openrouter.ai/docs

---

## Autor

Felipe Bossolani
