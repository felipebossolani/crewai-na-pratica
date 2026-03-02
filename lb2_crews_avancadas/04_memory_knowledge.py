"""
LB2 — Cap 2.4: Memory e Knowledge
====================================
Demo: como Memory e Knowledge melhoram a qualidade dos agentes.

Demonstra:
- Crew SEM memory (baseline)
- Crew COM memory (short-term + entity)
- Knowledge source: agentes com acesso a documentos da empresa

Compara os outputs para mostrar o impacto real.

Execução:
    python lb2_crews_avancadas/04_memory_knowledge.py [--modo sem_memory|com_memory|com_knowledge|todos]
"""

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from crewai import Agent, Task, Crew, Process
from crewai.knowledge.source.text_file_knowledge_source import TextFileKnowledgeSource
from config import llm
from lb2_crews_avancadas.tools_lb2 import pesquisar_dados_mercado


# ============================================================
# KNOWLEDGE SOURCE — documentos internos da empresa
# ============================================================
# Em produção: PDFs, Notion pages, Confluence, Google Docs.
# Aqui usamos um .txt para demo funcionar sem infraestrutura.

# Verifica se o arquivo de conhecimento existe, cria se não
KNOWLEDGE_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), "knowledge")
KNOWLEDGE_FILE = os.path.join(KNOWLEDGE_DIR, "estrategia_empresa.txt")

if not os.path.exists(KNOWLEDGE_FILE):
    os.makedirs(KNOWLEDGE_DIR, exist_ok=True)
    with open(KNOWLEDGE_FILE, "w", encoding="utf-8") as f:
        f.write("""
# Estratégia da Empresa — Documento Interno (Confidencial)

## Missão
Democratizar o acesso a automação inteligente para empresas mid-market
no Brasil, usando IA generativa como base tecnológica.

## Posicionamento
- Foco: empresas de 200-2000 funcionários
- Diferencial: integração nativa com stack brasileiro (TOTVS, SAP B1, Omie)
- Modelo: SaaS com onboarding white-glove (consultoria inclusa no primeiro ano)

## Metas 2025
1. Atingir 150 clientes ativos (atual: 87)
2. Reduzir churn para < 3% (atual: 3.8%)
3. Lançar módulo de analytics preditivo (concorrer com DataPulse)
4. Expandir para mercado de e-commerce (novo vertical)

## Produtos Atuais
- AutoAgent: plataforma de automação de workflows com agentes de IA
- AgentStudio: interface low-code para criação de agentes customizados
- AgentAPI: API para integração de agentes em sistemas existentes

## Restrições
- Budget de marketing: R$ 2M (total para o ano)
- Time de engenharia: 22 pessoas (meta: 35 até Q4)
- Runway: 18 meses (Série A de R$ 25M fechada em set/2024)

## O que NÃO fazer
- Não competir em preço (nosso diferencial é valor, não custo)
- Não entrar em enterprise (> 5000 funcionários) antes de 2026
- Não desenvolver modelo próprio de LLM (usar APIs: OpenAI, Anthropic, Google)
""")


# ============================================================
# AGENTS — usados em todas as variações
# ============================================================

def criar_agentes():
    """Cria agentes frescos para cada execução."""
    pesquisador = Agent(
        role="Pesquisador de Mercado",
        goal="Coletar dados sobre concorrentes relevantes para nossa estratégia",
        backstory=(
            "Analista sênior de inteligência competitiva. Foco em concorrentes "
            "diretos no setor de IA generativa para mid-market. Sempre contextualiza "
            "os dados do concorrente em relação à NOSSA posição no mercado."
        ),
        tools=[pesquisar_dados_mercado],
        llm=llm,
        verbose=True,
    )

    analista = Agent(
        role="Analista Estratégico",
        goal="Analisar concorrentes à luz da nossa estratégia e metas",
        backstory=(
            "Estrategista de negócios que conhece profundamente a empresa. "
            "Nunca analisa concorrentes no vácuo — sempre conecta com as "
            "nossas metas, restrições e posicionamento. Prioriza insights "
            "que levam a decisões, não a mais pesquisa."
        ),
        llm=llm,
        verbose=True,
    )

    return pesquisador, analista


# ============================================================
# TASKS
# ============================================================

def criar_tasks(pesquisador, analista):
    """Cria tasks para o pipeline."""
    tarefa_pesquisa = Task(
        description=(
            "Use a ferramenta 'Pesquisar Dados de Mercado' para coletar "
            "informações sobre TechNova AI (nosso principal concorrente). "
            "Foque em dados que impactam diretamente nosso negócio."
        ),
        expected_output=(
            "Ficha do concorrente em Markdown com foco em: "
            "onde ele nos ameaça, onde ele é fraco, "
            "e o que isso significa para nós."
        ),
        agent=pesquisador,
    )

    tarefa_analise = Task(
        description=(
            "Analise TechNova AI em relação à NOSSA estratégia. "
            "Considere: nossas metas 2025, nosso posicionamento, "
            "nosso budget e restrições. Que ações devemos tomar "
            "nos próximos 30 dias considerando o que este concorrente "
            "está fazendo?"
        ),
        expected_output=(
            "Análise estratégica em Markdown: "
            "1. Resumo da ameaça (3 linhas), "
            "2. Impacto nas nossas metas 2025, "
            "3. Ações recomendadas (3 itens com prazo de 30 dias). "
            "Cada ação deve considerar nosso budget e tamanho do time."
        ),
        agent=analista,
        context=[tarefa_pesquisa],
    )

    return tarefa_pesquisa, tarefa_analise


# ============================================================
# MODO 1: SEM MEMORY (baseline)
# ============================================================

def rodar_sem_memory():
    print("\n" + "=" * 60)
    print("  MODO 1: SEM MEMORY (baseline)")
    print("  Agentes sem memória nem conhecimento interno")
    print("=" * 60 + "\n")

    pesquisador, analista = criar_agentes()
    tarefa_pesquisa, tarefa_analise = criar_tasks(pesquisador, analista)

    crew = Crew(
        agents=[pesquisador, analista],
        tasks=[tarefa_pesquisa, tarefa_analise],
        process=Process.sequential,
        verbose=True,
        # memory=False é o default
    )
    return crew.kickoff()


# ============================================================
# MODO 2: COM MEMORY
# ============================================================
# Memory permite que agentes lembrem de interações anteriores.
# - short_term_memory: lembra do contexto DESTA execução
# - entity_memory: lembra de ENTIDADES mencionadas (pessoas, empresas)
# - long_term_memory: lembra ENTRE execuções (persistente)

def rodar_com_memory():
    print("\n" + "=" * 60)
    print("  MODO 2: COM MEMORY")
    print("  short_term + entity memory ativadas")
    print("=" * 60 + "\n")

    pesquisador, analista = criar_agentes()
    tarefa_pesquisa, tarefa_analise = criar_tasks(pesquisador, analista)

    crew = Crew(
        agents=[pesquisador, analista],
        tasks=[tarefa_pesquisa, tarefa_analise],
        process=Process.sequential,
        verbose=True,
        memory=True,  # ← Ativa short-term + entity memory
        # Para long-term memory (persiste entre execuções):
        # memory_config={
        #     "provider": "mem0",  # ou "rag"
        #     "config": {"model": "gpt-4o-mini", "api_key": "..."}
        # }
    )
    return crew.kickoff()


# ============================================================
# MODO 3: COM KNOWLEDGE SOURCE
# ============================================================
# Knowledge dá ao agente acesso a documentos da empresa.
# Diferença de Memory:
# - Memory = lembra de conversas/execuções passadas
# - Knowledge = acessa base de documentos/dados estruturados

def rodar_com_knowledge():
    print("\n" + "=" * 60)
    print("  MODO 3: COM KNOWLEDGE SOURCE")
    print("  Agentes com acesso ao documento de estratégia")
    print("=" * 60 + "\n")

    # Cria knowledge source a partir do arquivo de estratégia
    knowledge_source = TextFileKnowledgeSource(
        file_paths=[KNOWLEDGE_FILE]
    )

    pesquisador, analista = criar_agentes()
    tarefa_pesquisa, tarefa_analise = criar_tasks(pesquisador, analista)

    crew = Crew(
        agents=[pesquisador, analista],
        tasks=[tarefa_pesquisa, tarefa_analise],
        process=Process.sequential,
        verbose=True,
        memory=True,
        knowledge_sources=[knowledge_source],  # ← Acesso a docs internos
    )
    return crew.kickoff()


# ============================================================
# EXECUÇÃO
# ============================================================
if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(
        description="Memory e Knowledge no CrewAI"
    )
    parser.add_argument(
        "--modo",
        choices=["sem_memory", "com_memory", "com_knowledge", "todos"],
        default="com_knowledge",
        help="Modo de execução (default: com_knowledge)",
    )
    args = parser.parse_args()

    os.makedirs("outputs", exist_ok=True)

    resultados = {}

    if args.modo in ("sem_memory", "todos"):
        resultados["sem_memory"] = rodar_sem_memory()
        with open("outputs/lb2_sem_memory.md", "w", encoding="utf-8") as f:
            f.write("# Análise SEM Memory\n\n")
            f.write(resultados["sem_memory"].raw)
        print("✅ Salvo em: outputs/lb2_sem_memory.md")

    if args.modo in ("com_memory", "todos"):
        resultados["com_memory"] = rodar_com_memory()
        with open("outputs/lb2_com_memory.md", "w", encoding="utf-8") as f:
            f.write("# Análise COM Memory\n\n")
            f.write(resultados["com_memory"].raw)
        print("✅ Salvo em: outputs/lb2_com_memory.md")

    if args.modo in ("com_knowledge", "todos"):
        resultados["com_knowledge"] = rodar_com_knowledge()
        with open("outputs/lb2_com_knowledge.md", "w", encoding="utf-8") as f:
            f.write("# Análise COM Knowledge\n\n")
            f.write(resultados["com_knowledge"].raw)
        print("✅ Salvo em: outputs/lb2_com_knowledge.md")

    # Comparação
    if args.modo == "todos" and len(resultados) > 1:
        print("\n" + "=" * 60)
        print("  COMPARAÇÃO DE OUTPUTS")
        print("=" * 60)
        for modo, resultado in resultados.items():
            output = resultado.raw
            # Conta menções a termos da estratégia interna
            termos_internos = [
                "metas 2025", "150 clientes", "churn", "3%",
                "mid-market", "TOTVS", "SAP B1", "R$ 2M",
                "budget", "22 pessoas", "Série A", "AgentStudio"
            ]
            mentions = sum(1 for t in termos_internos if t.lower() in output.lower())
            print(f"  {modo:15s}: {len(output):5d} chars | "
                  f"Refs internas: {mentions}/{len(termos_internos)} | "
                  f"Tokens: {resultado.token_usage}")
        print()
        print("  💡 Quanto mais referências internas, mais contextualizada a análise.")
        print("  O modo com_knowledge deve ter significativamente mais refs.")
