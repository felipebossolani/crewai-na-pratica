"""
LB1 — Cap 1.3: Sequential vs Hierarchical
==========================================
Demo: mesma tarefa rodando nos dois modos para comparar.

- Sequential: Pesquisador → Analista → Redator (ordem fixa)
- Hierarchical: Manager decide quem faz o quê e em que ordem

Execução:
    python lb1_fundamentos/02_sequential_vs_hierarchical.py
"""

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from crewai import Agent, Task, Crew, Process
from config import llm, manager_llm


# ============================================================
# AGENTS — time de 3 para análise competitiva
# ============================================================

pesquisador = Agent(
    role="Pesquisador de Mercado",
    goal="Coletar informações detalhadas sobre concorrentes do setor de IA",
    backstory=(
        "Analista de mercado sênior com 10 anos em inteligência competitiva "
        "no setor de tecnologia. Especialista em identificar movimentações "
        "estratégicas e organizar dados de forma estruturada."
    ),
    llm=llm,
    verbose=True,
)

analista = Agent(
    role="Analista Estratégico",
    goal="Analisar dados de mercado e identificar oportunidades e ameaças",
    backstory=(
        "Estrategista de negócios com background em consultoria (ex-McKinsey). "
        "Especialista em análise SWOT e identificação de gaps de mercado. "
        "Sempre quantifica o impacto quando possível."
    ),
    llm=llm,
    verbose=True,
)

redator = Agent(
    role="Redator Executivo",
    goal="Produzir relatórios claros e acionáveis para tomada de decisão",
    backstory=(
        "Redator técnico sênior especializado em relatórios para C-level. "
        "Transforma análises complexas em narrativas claras com "
        "recomendações práticas e próximos passos concretos."
    ),
    llm=llm,
    verbose=True,
)


# ============================================================
# TASKS
# ============================================================

tarefa_pesquisa = Task(
    description=(
        "Pesquise sobre as empresas TechNova AI e DataPulse. "
        "Para cada uma, levante: segmento, produtos, público-alvo, "
        "diferencial e última notícia relevante."
    ),
    expected_output="Ficha comparativa das duas empresas em Markdown.",
    agent=pesquisador,
)

tarefa_analise = Task(
    description=(
        "Com base na pesquisa, faça uma análise comparativa entre "
        "TechNova AI e DataPulse. Identifique: pontos fortes de cada uma, "
        "gaps que podemos explorar, e riscos para nosso negócio."
    ),
    expected_output="Análise SWOT comparativa com oportunidades destacadas.",
    agent=analista,
)

tarefa_relatorio = Task(
    description=(
        "Consolide a pesquisa e análise em um relatório executivo de 1 página. "
        "Inclua: resumo do cenário competitivo, top 3 oportunidades, "
        "top 3 riscos, e recomendações com próximos passos."
    ),
    expected_output="Relatório executivo com recomendações acionáveis.",
    agent=redator,
)


# ============================================================
# MODO 1: SEQUENTIAL
# ============================================================
# Tasks executam na ordem definida: pesquisa → análise → relatório.
# Previsível, fácil de debugar, ideal quando a sequência é clara.

def rodar_sequential():
    print("\n" + "=" * 60)
    print("  MODO SEQUENTIAL")
    print("  Ordem fixa: Pesquisador → Analista → Redator")
    print("=" * 60 + "\n")

    crew = Crew(
        agents=[pesquisador, analista, redator],
        tasks=[tarefa_pesquisa, tarefa_analise, tarefa_relatorio],
        process=Process.sequential,
        verbose=True,
    )
    resultado = crew.kickoff()
    return resultado


# ============================================================
# MODO 2: HIERARCHICAL
# ============================================================
# Um manager agent decide a ordem e distribui as tasks.
# Mais flexível, mas menos previsível. Ideal quando o manager
# precisa decidir dinamicamente quem faz o quê.

def rodar_hierarchical():
    print("\n" + "=" * 60)
    print("  MODO HIERARCHICAL")
    print("  Manager decide a ordem e distribui as tasks")
    print("=" * 60 + "\n")

    crew = Crew(
        agents=[pesquisador, analista, redator],
        tasks=[tarefa_pesquisa, tarefa_analise, tarefa_relatorio],
        process=Process.hierarchical,
        manager_llm=manager_llm,
        verbose=True,
    )
    resultado = crew.kickoff()
    return resultado


# ============================================================
# EXECUÇÃO — escolha o modo
# ============================================================
if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(
        description="Compara Sequential vs Hierarchical no CrewAI"
    )
    parser.add_argument(
        "--modo",
        choices=["sequential", "hierarchical", "ambos"],
        default="sequential",
        help="Modo de execução (default: sequential)",
    )
    args = parser.parse_args()

    os.makedirs("outputs", exist_ok=True)

    if args.modo in ("sequential", "ambos"):
        resultado_seq = rodar_sequential()
        with open("outputs/lb1_sequential.md", "w", encoding="utf-8") as f:
            f.write("# Relatório — Modo Sequential\n\n")
            f.write(resultado_seq.raw)
        print("\n✅ Sequential salvo em: outputs/lb1_sequential.md")

    if args.modo in ("hierarchical", "ambos"):
        resultado_hier = rodar_hierarchical()
        with open("outputs/lb1_hierarchical.md", "w", encoding="utf-8") as f:
            f.write("# Relatório — Modo Hierarchical\n\n")
            f.write(resultado_hier.raw)
        print("\n✅ Hierarchical salvo em: outputs/lb1_hierarchical.md")

    if args.modo == "ambos":
        print("\n" + "=" * 60)
        print("  COMPARAÇÃO")
        print("=" * 60)
        print(f"  Sequential:   {len(resultado_seq.raw)} caracteres")
        print(f"  Hierarchical: {len(resultado_hier.raw)} caracteres")
        print("  Confira os dois arquivos em outputs/ para comparar.")
