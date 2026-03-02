"""
LB2 — Cap 2.2: Task Chains — Context, Dependencies e Validação
================================================================
Demo: como estruturar tasks que se alimentam mutuamente.

Mostra 3 patterns de task design:
1. Context simples: task B recebe output de task A
2. Context múltiplo: task C recebe output de A e B
3. Validação intermediária: task D valida output de C

O Reviewer (novo papel) entra como guardrail — se o relatório
não passou nos critérios, o output mostra o que precisa melhorar.

Execução:
    python lb2_crews_avancadas/02_task_chains.py
"""

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from crewai import Agent, Task, Crew, Process
from config import llm
from lb2_crews_avancadas.tools_lb2 import pesquisar_dados_mercado, gerar_relatorio


# ============================================================
# AGENTS — 4 papéis, incluindo Reviewer
# ============================================================

pesquisador = Agent(
    role="Pesquisador de Mercado",
    goal="Coletar dados estruturados sobre concorrentes",
    backstory=(
        "Analista de mercado sênior com 10 anos em inteligência competitiva. "
        "Especialista em coleta estruturada — sempre entrega dados organizados "
        "por categoria, nunca em texto corrido. Prioriza dados verificáveis "
        "e sempre indica a fonte ou nível de confiança da informação."
    ),
    tools=[pesquisar_dados_mercado],
    llm=llm,
    verbose=True,
)

analista = Agent(
    role="Analista Estratégico",
    goal="Produzir análise comparativa com insights acionáveis",
    backstory=(
        "Estrategista com 8 anos de consultoria (ex-McKinsey). "
        "Nunca descreve dados — sempre interpreta. Para cada fato, "
        "extrai o 'e daí?' (so what?). Prioriza insights que levam "
        "a ação, não a mais pesquisa."
    ),
    llm=llm,
    verbose=True,
)

redator = Agent(
    role="Redator Executivo",
    goal="Produzir relatório de 1 página para diretoria",
    backstory=(
        "Redator técnico sênior para C-level. Regra de ouro: "
        "se a diretoria precisa de mais de 5 minutos para ler, "
        "está longo demais. Sempre inclui 'E agora?' com prazos."
    ),
    tools=[gerar_relatorio],
    llm=llm,
    verbose=True,
)

# NOVO: Reviewer — valida qualidade antes de entregar
revisor = Agent(
    role="Revisor de Qualidade",
    goal="Validar completude e qualidade do relatório executivo",
    backstory=(
        "QA Analyst com experiência em revisão de deliverables corporativos. "
        "Avalia cada relatório contra 5 critérios: completude (todas as seções "
        "presentes?), clareza (linguagem objetiva?), acionabilidade "
        "(recomendações com prazos?), consistência (dados batem com a análise?), "
        "e concisão (dentro do limite de 1 página?)."
    ),
    llm=llm,
    verbose=True,
)


# ============================================================
# TASKS — demonstrando 3 patterns de context
# ============================================================

# TASK 1: Pesquisa (sem dependências — é a raiz do pipeline)
tarefa_pesquisa = Task(
    description=(
        "Use a ferramenta 'Pesquisar Dados de Mercado' para coletar "
        "informações sobre TechNova AI, DataPulse e AgentForge. "
        "Pesquise cada empresa separadamente. Organize em fichas "
        "com categorias idênticas para facilitar comparação."
    ),
    expected_output=(
        "3 fichas de empresa em Markdown, cada uma com: "
        "Segmento, Fundação, Funding, Funcionários, Produtos, "
        "Clientes-alvo, Diferencial, Última Notícia."
    ),
    agent=pesquisador,
)

# TASK 2: Análise — context simples (recebe pesquisa)
tarefa_analise = Task(
    description=(
        "Com base nas fichas de pesquisa, produza uma análise "
        "comparativa das 3 empresas. Para cada concorrente, identifique: "
        "principal ameaça ao nosso negócio, principal gap que podemos "
        "explorar, e nível de urgência (alto/médio/baixo)."
    ),
    expected_output=(
        "Tabela comparativa em Markdown com colunas: Empresa, "
        "Ameaça Principal, Gap Explorável, Urgência. "
        "Seguida de 1 parágrafo de síntese com a recomendação principal."
    ),
    agent=analista,
    context=[tarefa_pesquisa],  # ← Pattern 1: context simples
)

# TASK 3: Relatório — context múltiplo (recebe pesquisa E análise)
tarefa_relatorio = Task(
    description=(
        "Consolide pesquisa e análise em um relatório executivo. "
        "Use a tool 'Gerar Relatório Markdown' para salvar. "
        "Máximo 1 página. Seções obrigatórias: Cenário (2 linhas), "
        "Concorrentes (tabela resumo), Oportunidades (top 3), "
        "Riscos (top 3), E Agora? (3 ações com prazo)."
    ),
    expected_output=(
        "Relatório de 1 página em Markdown salvo via tool. "
        "Tom executivo. Todas as seções obrigatórias presentes. "
        "Recomendações com prazos concretos (ex: 'até 15/mar')."
    ),
    agent=redator,
    context=[tarefa_pesquisa, tarefa_analise],  # ← Pattern 2: context múltiplo
)

# TASK 4: Revisão — validação do output anterior
tarefa_revisao = Task(
    description=(
        "Revise o relatório executivo gerado pelo Redator. "
        "Avalie contra 5 critérios:\n"
        "1. COMPLETUDE: todas as seções obrigatórias estão presentes?\n"
        "2. CLAREZA: linguagem objetiva, sem jargão desnecessário?\n"
        "3. ACIONABILIDADE: recomendações têm prazos e responsáveis?\n"
        "4. CONSISTÊNCIA: dados da análise batem com o relatório?\n"
        "5. CONCISÃO: cabe em 1 página (menos de 500 palavras)?\n\n"
        "Dê uma nota de 1-10 para cada critério e uma nota final. "
        "Se a nota final for < 7, liste o que precisa melhorar."
    ),
    expected_output=(
        "Scorecard em Markdown: tabela com 5 critérios, nota de cada um "
        "(1-10), nota final. Se < 7: lista de melhorias necessárias. "
        "Se >= 7: 'APROVADO — pronto para enviar à diretoria.'"
    ),
    agent=revisor,
    context=[tarefa_relatorio],  # ← Pattern 3: validação do output anterior
)


# ============================================================
# CREW — Pipeline completo: Pesquisa → Análise → Relatório → Revisão
# ============================================================

crew = Crew(
    agents=[pesquisador, analista, redator, revisor],
    tasks=[tarefa_pesquisa, tarefa_analise, tarefa_relatorio, tarefa_revisao],
    process=Process.sequential,
    verbose=True,
)


# ============================================================
# EXECUÇÃO
# ============================================================
if __name__ == "__main__":
    print("=" * 60)
    print("  TASK CHAINS — Pipeline com Validação")
    print("  Agentes: Pesquisador → Analista → Redator → Revisor")
    print("  Patterns: context simples, múltiplo e validação")
    print("=" * 60)
    print()

    os.makedirs("outputs", exist_ok=True)
    resultado = crew.kickoff()

    print()
    print("=" * 60)
    print("  SCORECARD DO REVISOR")
    print("=" * 60)
    print(resultado.raw)

    with open("outputs/lb2_task_chains_review.md", "w", encoding="utf-8") as f:
        f.write("# Task Chains — Scorecard de Revisão\n\n")
        f.write(resultado.raw)
    print("\n✅ Scorecard salvo em: outputs/lb2_task_chains_review.md")

    print(f"\n📊 Métricas:")
    print(f"   Tokens usados: {resultado.token_usage}")
