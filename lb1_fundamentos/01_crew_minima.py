"""
LB1 — Cap 1.2: Crew Mínima
===========================
Demo: 2 agentes (Researcher + Writer) analisando um concorrente.

Este é o "Hello World" do CrewAI. O objetivo é mostrar a anatomia
básica: Agent, Task, Crew — e como eles se conectam.

Execução:
    python lb1_fundamentos/01_crew_minima.py
"""

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from crewai import Agent, Task, Crew, Process
from config import llm


# ============================================================
# 1. AGENTS — quem são os membros do time
# ============================================================
# Cada agente tem: role (cargo), goal (objetivo), backstory (contexto).
# A backstory é o que mais impacta a qualidade do output.

pesquisador = Agent(
    role="Pesquisador de Mercado",
    goal="Coletar e organizar informações relevantes sobre empresas concorrentes",
    backstory=(
        "Você é um analista de mercado sênior com 10 anos de experiência "
        "em inteligência competitiva no setor de tecnologia. Você sabe "
        "identificar sinais fracos de movimentação estratégica e sempre "
        "organiza informações de forma estruturada e acionável."
    ),
    llm=llm,
    verbose=True,
)

redator = Agent(
    role="Redator de Relatórios",
    goal="Transformar dados brutos de pesquisa em relatórios claros e acionáveis",
    backstory=(
        "Você é um redator técnico especializado em relatórios executivos "
        "para C-level. Seu diferencial é transformar dados complexos em "
        "narrativas claras com recomendações práticas. Você sempre inclui "
        "uma seção de 'E agora?' com próximos passos concretos."
    ),
    llm=llm,
    verbose=True,
)


# ============================================================
# 2. TASKS — o que cada agente deve fazer
# ============================================================
# Cada task tem: description (o quê), expected_output (como entregar),
# agent (quem executa).

tarefa_pesquisa = Task(
    description=(
        "Pesquise sobre a empresa TechNova AI. Levante informações sobre: "
        "segmento de atuação, principais produtos, público-alvo, "
        "diferencial competitivo e última movimentação relevante. "
        "Organize em tópicos claros."
    ),
    expected_output=(
        "Relatório estruturado em Markdown com seções: "
        "Visão Geral, Produtos, Público-Alvo, Diferenciais, "
        "Movimentações Recentes."
    ),
    agent=pesquisador,
)

tarefa_relatorio = Task(
    description=(
        "Com base na pesquisa realizada, escreva um relatório executivo "
        "de 1 página sobre a TechNova AI. O relatório deve incluir: "
        "resumo da empresa, pontos fortes, pontos de atenção, e uma seção "
        "'E agora?' com 3 recomendações acionáveis para nossa equipe."
    ),
    expected_output=(
        "Relatório executivo em Markdown, tom profissional, "
        "com seções: Resumo, Pontos Fortes, Pontos de Atenção, "
        "Recomendações (3 itens acionáveis)."
    ),
    agent=redator,
)


# ============================================================
# 3. CREW — o orquestrador que conecta tudo
# ============================================================
# Process.sequential = tasks executam em ordem (pesquisa → relatório).
# O output de uma task vira contexto da próxima automaticamente.

crew = Crew(
    agents=[pesquisador, redator],
    tasks=[tarefa_pesquisa, tarefa_relatorio],
    process=Process.sequential,
    verbose=True,
)


# ============================================================
# 4. EXECUÇÃO
# ============================================================
if __name__ == "__main__":
    print("=" * 60)
    print("  CREW MÍNIMA — Análise de Concorrente")
    print("  Agentes: Pesquisador + Redator")
    print("  Processo: Sequential")
    print("=" * 60)
    print()

    resultado = crew.kickoff()

    print()
    print("=" * 60)
    print("  RESULTADO FINAL")
    print("=" * 60)
    print(resultado.raw)

    # Salva output em arquivo
    os.makedirs("outputs", exist_ok=True)
    with open("outputs/lb1_crew_minima.md", "w", encoding="utf-8") as f:
        f.write(f"# Análise de Concorrente — TechNova AI\n\n")
        f.write(resultado.raw)
    print("\n✅ Relatório salvo em: outputs/lb1_crew_minima.md")
