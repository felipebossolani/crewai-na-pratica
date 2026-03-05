"""
LB2 — Cap 2.3: Integração de Tools — 3 Abordagens
====================================================
Demo: mostra os 3 tipos de tool integration no CrewAI.

1. Custom tool via @tool decorator (rápido, simples)
2. Custom tool via BaseTool class (Pydantic validation, mais controle)
3. Pattern MCP — conectando agentes a servidores MCP

Também demonstra:
- Segurança: restringindo quais tools cada agente pode acessar
- Fallback: o que acontece quando uma tool falha

Execução:
    python lb2_crews_avancadas/03_tools_showcase.py
"""

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from crewai import Agent, Task, Crew, Process
from crewai.tools import tool, BaseTool
from pydantic import BaseModel, Field
from typing import Type
from datetime import datetime
from config import llm


# ============================================================
# TOOL 1: @tool decorator — rápido e simples
# ============================================================
# Melhor para: tools simples, prototipagem, demos.
# Limitação: sem validação de input via Pydantic.

@tool("Buscar Notícias do Setor")
def buscar_noticias(setor: str) -> str:
    """
    Busca as últimas notícias de um setor de mercado.
    Retorna 3-5 headlines com data e fonte.
    Use para contextualizar análises com informações recentes.
    """
    # Simulado para demo — em produção, usar NewsAPI, Serper, etc.
    noticias = {
        "IA generativa": [
            {"data": "2025-02-20", "fonte": "TechCrunch",
             "titulo": "Startups de IA generativa captam US$ 2.8B no Q1 2025"},
            {"data": "2025-02-18", "fonte": "Bloomberg",
             "titulo": "Mercado de automação com IA deve atingir US$ 50B até 2027"},
            {"data": "2025-02-15", "fonte": "Valor Econômico",
             "titulo": "Brasil é o 4º maior mercado de IA generativa em adoção empresarial"},
        ],
        "e-commerce": [
            {"data": "2025-02-19", "fonte": "E-commerce Brasil",
             "titulo": "GMV do e-commerce brasileiro cresce 18% em janeiro/2025"},
            {"data": "2025-02-17", "fonte": "Forbes",
             "titulo": "IA preditiva reduz stockout em 35% nos maiores varejistas"},
            {"data": "2025-02-14", "fonte": "Meio & Mensagem",
             "titulo": "Personalização com IA aumenta ticket médio em 22%"},
        ],
    }

    if setor.lower() in noticias:
        resultado = f"## Últimas Notícias — {setor}\n\n"
        for n in noticias[setor.lower()]:
            resultado += f"- **[{n['data']}]** ({n['fonte']}) {n['titulo']}\n"
        return resultado
    else:
        setores = ", ".join(noticias.keys())
        return f"Setor '{setor}' não encontrado. Setores disponíveis: {setores}"


# ============================================================
# TOOL 2: BaseTool class — com Pydantic validation
# ============================================================
# Melhor para: tools de produção, inputs complexos, documentação.
# Vantagem: validação automática, schema explícito, error handling.

class ScoreCompetitivoInput(BaseModel):
    """Schema de entrada — validado automaticamente pelo Pydantic."""
    empresa: str = Field(
        ..., description="Nome da empresa a avaliar"
    )
    criterios: str = Field(
        default="produto,mercado,time,funding",
        description="Critérios separados por vírgula"
    )


class ScoreCompetitivoTool(BaseTool):
    name: str = "Calcular Score Competitivo"
    description: str = (
        "Calcula um score competitivo (0-100) para uma empresa "
        "baseado em critérios como produto, mercado, time e funding. "
        "Use para comparações quantitativas entre concorrentes."
    )
    args_schema: Type[BaseModel] = ScoreCompetitivoInput

    def _run(self, empresa: str, criterios: str = "produto,mercado,time,funding") -> str:
        # Scores simulados — em produção, calcular com dados reais
        scores_db = {
            "TechNova AI": {"produto": 82, "mercado": 75, "time": 70, "funding": 85},
            "DataPulse": {"produto": 78, "mercado": 68, "time": 65, "funding": 60},
            "AgentForge": {"produto": 70, "mercado": 55, "time": 60, "funding": 45},
        }

        if empresa not in scores_db:
            return f"Empresa '{empresa}' não encontrada na base de scores."

        crits = [c.strip() for c in criterios.split(",")]
        scores = scores_db[empresa]
        resultado = f"## Score Competitivo — {empresa}\n\n"
        resultado += "| Critério | Score (0-100) |\n|----------|---------------|\n"

        total = 0
        count = 0
        for c in crits:
            if c in scores:
                resultado += f"| {c.capitalize()} | {scores[c]} |\n"
                total += scores[c]
                count += 1

        media = total / count if count > 0 else 0
        resultado += f"\n**Score Final: {media:.0f}/100**\n"

        if media >= 75:
            resultado += "⚠️ Concorrente forte — monitorar de perto.\n"
        elif media >= 60:
            resultado += "📊 Concorrente moderado — oportunidades de diferenciação.\n"
        else:
            resultado += "✅ Concorrente emergente — vantagem competitiva atual.\n"

        return resultado


calcular_score = ScoreCompetitivoTool()


# ============================================================
# TOOL 3: Pattern MCP — demonstração conceitual
# ============================================================
# CrewAI pode conectar a servidores MCP existentes via MCPServerAdapter.
# Aqui mostramos o PATTERN — a conexão real depende de um server rodando.
#
# from crewai_tools import MCPServerAdapter
#
# mcp_tools = MCPServerAdapter(
#     server_params={
#         "url": "http://localhost:3001/sse",  # MCP server URL
#         "transport": "sse",
#     }
# )
# # Isso retorna uma lista de tools que o MCP server expõe.
# # Cada tool vira acessível ao agente normalmente.
#
# Exemplo com filesystem MCP server:
# mcp_tools = MCPServerAdapter(
#     server_params={
#         "command": "npx",
#         "args": ["-y", "@modelcontextprotocol/server-filesystem", "/tmp/data"],
#     }
# )

@tool("Consultar Base Interna via MCP (simulado)")
def consultar_base_mcp(query: str) -> str:
    """
    Simula consulta a uma base de dados interna via MCP server.
    Em produção, isso seria uma conexão real a um MCP server
    que expõe dados do CRM, ERP ou data warehouse.
    """
    # Simulação — em produção, o MCPServerAdapter faria isso
    respostas = {
        "market_share": (
            "## Market Share Estimado (setor IA generativa mid-market)\n"
            "- TechNova AI: 15%\n"
            "- DataPulse: 8%\n"
            "- AgentForge: 3%\n"
            "- Nossa empresa: 12%\n"
            "- Outros: 62%\n"
        ),
        "churn_rate": (
            "## Churn Rate — Nossos Clientes\n"
            "- Q4 2024: 4.2%\n"
            "- Q1 2025: 3.8% (↓ 0.4pp)\n"
            "- Principal motivo: funcionalidades disponíveis em concorrentes\n"
        ),
        "nps": (
            "## NPS — Últimos 3 meses\n"
            "- Score: 62 (zona de qualidade)\n"
            "- Promotores: 45%\n"
            "- Detratores: 12%\n"
            "- Principal elogio: suporte técnico\n"
            "- Principal crítica: falta de integrações\n"
        ),
    }

    # Busca por keyword match
    for key, resp in respostas.items():
        if key.replace("_", " ") in query.lower() or key in query.lower():
            return resp

    return (
        f"Query '{query}' não encontrada na base interna. "
        f"Dados disponíveis: {', '.join(respostas.keys())}"
    )


# ============================================================
# AGENTS — cada um com tools específicas (princípio do menor privilégio)
# ============================================================

pesquisador = Agent(
    role="Pesquisador de Mercado",
    goal="Coletar dados de mercado e da base interna",
    backstory=(
        "Analista sênior em inteligência competitiva. Usa múltiplas "
        "fontes: notícias do setor, dados de mercado e base interna "
        "da empresa. Sempre cruza fontes para validar informações."
    ),
    tools=[buscar_noticias, consultar_base_mcp],  # Busca externa + interna
    llm=llm,
    verbose=True,
)

analista = Agent(
    role="Analista Quantitativo",
    goal="Produzir análise comparativa com scores e métricas",
    backstory=(
        "Data analyst com 6 anos em competitive intelligence. "
        "Prefere números a opiniões. Sempre que possível, quantifica "
        "com scores e rankings. Usa frameworks: SWOT, Porter, BCG matrix."
    ),
    tools=[calcular_score],  # Só precisa do score — sem acesso a dados brutos
    llm=llm,
    verbose=True,
)

redator = Agent(
    role="Redator Executivo",
    goal="Consolidar insights em briefing acionável",
    backstory=(
        "Redator sênior de intelligence reports. Máximo 1 página. "
        "Cada parágrafo termina com uma implicação para o negócio. "
        "Seção final sempre é 'Decisões Necessárias' (não 'Recomendações')."
    ),
    # Redator não tem tools — só recebe via context
    llm=llm,
    verbose=True,
)


# ============================================================
# TASKS
# ============================================================

tarefa_pesquisa = Task(
    description=(
        "1. Use 'Buscar Notícias do Setor' para IA generativa e e-commerce.\n"
        "2. Use 'Consultar Base Interna' para market_share e nps.\n"
        "3. Organize tudo em um briefing de contexto."
    ),
    expected_output=(
        "Briefing de contexto em Markdown com 3 seções: "
        "Notícias Relevantes, Market Share, NPS Interno. "
        "Cada seção com dados factuais, sem interpretação."
    ),
    agent=pesquisador,
)

tarefa_analise = Task(
    description=(
        "1. Use 'Calcular Score Competitivo' para TechNova AI, DataPulse e AgentForge.\n"
        "2. Compare os scores entre si e com o contexto de mercado.\n"
        "3. Identifique quem é a maior ameaça e onde está o maior gap."
    ),
    expected_output=(
        "Dashboard de scores em Markdown: tabela com 3 empresas, "
        "scores por critério, score final. Ranking de ameaça "
        "(1=mais perigoso). Conclusão em 3 linhas."
    ),
    agent=analista,
    context=[tarefa_pesquisa],
)

tarefa_relatorio = Task(
    description=(
        "Consolide o briefing de contexto e o dashboard de scores "
        "em um intelligence briefing de 1 página para a diretoria. "
        "Foco: quais decisões a diretoria precisa tomar ESTA SEMANA "
        "com base nos dados coletados."
    ),
    expected_output=(
        "Intelligence briefing de 1 página: "
        "Cenário (3 linhas), Dashboard (tabela), "
        "Decisões Necessárias (3 itens com prazo e responsável)."
    ),
    agent=redator,
    context=[tarefa_pesquisa, tarefa_analise],
)


# ============================================================
# CREW
# ============================================================

crew = Crew(
    agents=[pesquisador, analista, redator],
    tasks=[tarefa_pesquisa, tarefa_analise, tarefa_relatorio],
    process=Process.sequential,
    verbose=True,
)


# ============================================================
# EXECUÇÃO
# ============================================================
if __name__ == "__main__":
    print("=" * 60)
    print("  TOOLS SHOWCASE — 3 Tipos de Integração")
    print("  @tool decorator + BaseTool + MCP pattern")
    print("  Tools por agente: Pesquisador(2) Analista(1) Redator(0)")
    print("=" * 60)
    print()

    os.makedirs("outputs", exist_ok=True)
    resultado = crew.kickoff()

    print()
    print("=" * 60)
    print("  INTELLIGENCE BRIEFING")
    print("=" * 60)
    print(resultado.raw)

    with open("outputs/lb2_tools_showcase.md", "w", encoding="utf-8") as f:
        f.write("# Intelligence Briefing — Tools Showcase\n\n")
        f.write(resultado.raw)
    print("\n✅ Briefing salvo em: outputs/lb2_tools_showcase.md")

    print(f"\n📊 Métricas:")
    print(f"   Tokens usados: {resultado.token_usage}")
