"""
LB2 — Cap 2.1 + 2.3: Crew com Tools Integradas
=================================================
Demo: evolução da Crew Mínima do LB1, agora com tools reais.

3 agentes (Pesquisador + Analista + Redator) com:
- Tool custom via @tool decorator (pesquisar_dados_mercado)
- Tool custom via BaseTool (GerarRelatorioTool)
- Demonstra como tools dão "mãos" aos agentes

Progresso no projeto: Inteligência Competitiva com ferramentas reais.

Execução:
    python lb2_crews_avancadas/01_crew_com_tools.py
"""

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from crewai import Agent, Task, Crew, Process
from config import llm
from lb2_crews_avancadas.tools_lb2 import pesquisar_dados_mercado, gerar_relatorio


# ============================================================
# 1. AGENTS — agora com tools atribuídas
# ============================================================
# Diferença do LB1: cada agente recebe as tools que precisa.
# Regra: 2-3 tools por agente. Mais que isso = contexto diluído.

pesquisador = Agent(
    role="Pesquisador de Mercado",
    goal="Coletar e organizar informações detalhadas sobre concorrentes",
    backstory=(
        "Analista de mercado sênior com 10 anos de experiência em "
        "inteligência competitiva no setor de tecnologia. Especialista "
        "em identificar sinais fracos de movimentação estratégica. "
        "Sempre organiza informações de forma estruturada, usando "
        "fontes primárias quando disponíveis."
    ),
    tools=[pesquisar_dados_mercado],  # ← Tool de pesquisa
    llm=llm,
    verbose=True,
)

analista = Agent(
    role="Analista Estratégico",
    goal="Analisar dados de mercado e produzir análise SWOT comparativa",
    backstory=(
        "Estrategista de negócios com background em consultoria "
        "(ex-McKinsey, 8 anos). Especialista em análise SWOT e "
        "identificação de gaps de mercado. Sempre quantifica o impacto "
        "quando possível e prioriza insights acionáveis sobre descrições."
    ),
    # Analyst não precisa de tools — ele recebe dados via context
    llm=llm,
    verbose=True,
)

redator = Agent(
    role="Redator Executivo",
    goal="Produzir relatórios claros e acionáveis para tomada de decisão",
    backstory=(
        "Redator técnico sênior especializado em relatórios para C-level. "
        "Transforma análises complexas em narrativas claras com "
        "recomendações práticas. Sempre inclui seção 'E agora?' com "
        "próximos passos concretos e prazos sugeridos."
    ),
    tools=[gerar_relatorio],  # ← Tool de geração de arquivo
    llm=llm,
    verbose=True,
)


# ============================================================
# 2. TASKS — com context explícito
# ============================================================
# Novidade do LB2: context=[] conecta tasks explicitamente.
# No sequential, o output da task anterior já vira contexto,
# mas context=[] permite apontar exatamente quais tasks alimentam qual.

tarefa_pesquisa = Task(
    description=(
        "Use a ferramenta 'Pesquisar Dados de Mercado' para coletar "
        "informações sobre TechNova AI e DataPulse. Para cada empresa, "
        "pesquise separadamente usando a tool. Organize os dados em "
        "uma ficha comparativa estruturada."
    ),
    expected_output=(
        "Ficha comparativa das duas empresas em Markdown com seções "
        "idênticas para cada uma: Segmento, Produtos, Público-Alvo, "
        "Diferencial, Funding, Última Notícia."
    ),
    agent=pesquisador,
)

tarefa_analise = Task(
    description=(
        "Com base na pesquisa coletada, faça uma análise SWOT comparativa "
        "entre TechNova AI e DataPulse do ponto de vista da NOSSA empresa "
        "(uma startup de IA generativa para mid-market). Identifique: "
        "forças e fraquezas de cada concorrente, oportunidades que podemos "
        "explorar, e ameaças ao nosso negócio."
    ),
    expected_output=(
        "Análise SWOT comparativa em Markdown com: tabela SWOT para "
        "cada concorrente, 3 oportunidades rankeadas por impacto, "
        "3 ameaças rankeadas por urgência."
    ),
    agent=analista,
    context=[tarefa_pesquisa],  # ← Recebe output da pesquisa
)

tarefa_relatorio = Task(
    description=(
        "Consolide a pesquisa e a análise SWOT em um relatório executivo "
        "para a diretoria. Use a ferramenta 'Gerar Relatório Markdown' "
        "para salvar o resultado. O relatório deve ter no máximo 1 página "
        "e incluir: resumo do cenário, top 3 oportunidades, top 3 riscos, "
        "e seção 'E agora?' com recomendações e prazos."
    ),
    expected_output=(
        "Relatório executivo de 1 página em Markdown. Tom profissional. "
        "Seções: Cenário Competitivo, Oportunidades (top 3), "
        "Riscos (top 3), Recomendações com prazos."
    ),
    agent=redator,
    context=[tarefa_pesquisa, tarefa_analise],  # ← Recebe ambas
)


# ============================================================
# 3. CREW — Sequential com tools
# ============================================================

crew = Crew(
    agents=[pesquisador, analista, redator],
    tasks=[tarefa_pesquisa, tarefa_analise, tarefa_relatorio],
    process=Process.sequential,
    verbose=True,
)


# ============================================================
# 4. EXECUÇÃO
# ============================================================
if __name__ == "__main__":
    print("=" * 60)
    print("  CREW COM TOOLS — Inteligência Competitiva")
    print("  Agentes: Pesquisador (tool) + Analista + Redator (tool)")
    print("  Processo: Sequential")
    print("  Tools: pesquisar_dados_mercado + gerar_relatorio")
    print("=" * 60)
    print()

    os.makedirs("outputs", exist_ok=True)
    resultado = crew.kickoff()

    print()
    print("=" * 60)
    print("  RESULTADO FINAL")
    print("=" * 60)
    print(resultado.raw)

    # Backup do resultado
    with open("outputs/lb2_crew_com_tools.md", "w", encoding="utf-8") as f:
        f.write("# Inteligência Competitiva — Crew com Tools\n\n")
        f.write(resultado.raw)
    print("\n✅ Relatório salvo em: outputs/lb2_crew_com_tools.md")

    # Métricas
    print(f"\n📊 Métricas:")
    print(f"   Tokens usados: {resultado.token_usage}")
