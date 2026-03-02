# 🤖 Desenvolva Sistemas Multi-Agentes com CrewAI

**Curso da formação AI Engineering — Tera**
**Expert: Felipe Bossolani**

---

## Sobre o Projeto

Este repositório contém todo o código-fonte do curso. O projeto-exemplo é um **sistema de inteligência competitiva** que evolui ao longo dos 3 Learning Blocks:

| LB | Tema | O que construímos |
|----|------|-------------------|
| LB1 | Fundamentos | Crew mínima (2 agentes) + comparação Sequential vs Hierarchical |
| LB2 | Criando Crews | Crews com tools reais, task chains, memory e knowledge |
| LB3 | Flows para Produção | Flow event-driven orquestrando múltiplas Crews com guardrails |

## Setup Rápido

```bash
# 1. Clone o repositório
git clone <url-do-repo>
cd crewai-course

# 2. Crie um ambiente virtual
python -m venv .venv
source .venv/bin/activate  # Linux/Mac
# .venv\Scripts\activate   # Windows

# 3. Instale as dependências
pip install -r requirements.txt

# 4. Configure a API key
cp .env.example .env
# Edite o .env com sua chave do OpenRouter
# Obtenha grátis em: https://openrouter.ai/keys
```

## Executando as Demos

### LB1 — Fundamentos

```bash
# Crew mínima: 2 agentes analisando um concorrente
python lb1_fundamentos/01_crew_minima.py

# Sequential vs Hierarchical
python lb1_fundamentos/02_sequential_vs_hierarchical.py --modo sequential
python lb1_fundamentos/02_sequential_vs_hierarchical.py --modo hierarchical
python lb1_fundamentos/02_sequential_vs_hierarchical.py --modo ambos
```

### LB2 — Criando Crews

```bash
# Crew com tools integradas (evolução do LB1)
python lb2_crews_avancadas/01_crew_com_tools.py

# Task chains: context, dependencies e validação (com Reviewer)
python lb2_crews_avancadas/02_task_chains.py

# Tools showcase: @tool + BaseTool + MCP pattern
python lb2_crews_avancadas/03_tools_showcase.py

# Memory e Knowledge: comparação de outputs
python lb2_crews_avancadas/04_memory_knowledge.py --modo sem_memory
python lb2_crews_avancadas/04_memory_knowledge.py --modo com_memory
python lb2_crews_avancadas/04_memory_knowledge.py --modo com_knowledge
python lb2_crews_avancadas/04_memory_knowledge.py --modo todos
```

### LB3 — Flows para Produção

```bash
# Flow básico com @start, @listen, @router
python lb3_flows/01_basic_flow.py

# Flow orquestrando 2 Crews
python lb3_flows/02_flow_with_crews.py

# Flow completo com guardrails (projeto final)
python lb3_flows/03_production_flow.py
```

## Sobre o LLM

O curso usa **OpenRouter** com o modelo `google/gemini-2.0-flash-exp:free` (gratuito).

Para trocar de provider, edite o `config.py`. Exemplos prontos para:
- OpenAI (GPT-4o)
- Anthropic (Claude)
- Groq (Llama 3)
- Ollama (local)

## Estrutura do Repositório

```
crewai-course/
├── config.py                  # Configuração de LLM (OpenRouter padrão)
├── requirements.txt
├── .env.example
├── tools/
│   ├── __init__.py
│   └── custom_tools.py        # Tools do projeto (market data + relatório)
├── lb1_fundamentos/
│   ├── 01_crew_minima.py      # Cap 1.2 — Crew com 2 agentes
│   └── 02_sequential_vs_hierarchical.py  # Cap 1.3 — comparação de modos
├── lb2_crews_avancadas/
│   ├── 01_crew_com_tools.py   # Cap 2.1+2.3 — Crew com tools reais
│   ├── 02_task_chains.py      # Cap 2.2 — Tasks com context + Reviewer
│   ├── 03_tools_showcase.py   # Cap 2.3 — @tool, BaseTool, MCP pattern
│   └── 04_memory_knowledge.py # Cap 2.4 — Memory e Knowledge
├── knowledge/
│   └── estrategia_empresa.txt # Documento interno para Knowledge demo
├── lb3_flows/
│   ├── 01_basic_flow.py       # Cap 3.2 — Flow básico
│   ├── 02_flow_with_crews.py  # Cap 3.3 — Flow + Crews
│   └── 03_production_flow.py  # Cap 3.4 — Flow completo (projeto final)
└── outputs/                   # Relatórios gerados pelas demos
```

## Licença

Código-fonte disponibilizado como material educacional do curso Tera.
