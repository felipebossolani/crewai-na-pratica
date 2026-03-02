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
from config import llm
from lb2_crews_avancadas.tools_lb2 import (
    buscar_noticias,
    calcular_score,
    consultar_base_mcp,
)


# ============================================================
# AGENTS — cada um com tools específicas (princípio do menor privilégio)
# ============================================================
# As tools estão definidas em tools_lb2.py — aqui só importamos.
# Na demo, abra tools_lb2.py para ver os 3 padrões:
#   1. @tool decorator: buscar_noticias, consultar_base_mcp
#   2. BaseTool class: calcular_score (ScoreCompetitivoTool)
#   3. Pattern MCP: consultar_base_mcp (simulado, com código real comentado)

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
