"""
LB3 — Cap 3.3: Orquestrando Crews dentro de Flows
====================================================
Demo: Flow como orquestrador de múltiplas Crews especializadas.

Demonstra:
- O pattern central: Flow controla o fluxo, Crews fazem o trabalho
- Passando state do Flow para inputs da Crew e vice-versa
- Múltiplas Crews em sequência: pesquisa → análise → relatório
- State acumulando resultados de cada Crew
- Knowledge source integrada ao Flow

Cenário: Pipeline completo de inteligência competitiva.
Flow orquestra 3 Crews especializadas, cada uma com seus agentes,
passando o estado entre elas. O resultado é um briefing executivo
que consolida pesquisa + análise + recomendações.

Execução:
    python lb3_flows_producao/02_flow_com_crews.py
    python lb3_flows_producao/02_flow_com_crews.py --empresas "TechNova AI,DataPulse"
"""

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from crewai.flow.flow import Flow, listen, start, router
from crewai import Agent, Task, Crew, Process
from crewai.knowledge.source.text_file_knowledge_source import TextFileKnowledgeSource
from pydantic import BaseModel, Field
from typing import List
from datetime import datetime

from config import llm
from lb2_crews_avancadas.tools_lb2 import (
    pesquisar_dados_mercado,
    buscar_noticias,
    calcular_score,
    gerar_relatorio,
)


# ============================================================
# 1. STATE — acumula resultados de cada Crew
# ============================================================

class IntelligenceState(BaseModel):
    """Estado tipado do Flow de inteligência competitiva.

    O state viaja entre as Crews, acumulando dados.
    Cada Crew lê o que precisa e escreve seu output.
    """
    empresas: List[str] = Field(
        default=["TechNova AI", "DataPulse", "AgentForge"],
        description="Lista de concorrentes a analisar",
    )
    # Outputs de cada Crew
    dados_pesquisa: str = Field(default="", description="Output da Crew de Pesquisa")
    analise_estrategica: str = Field(default="", description="Output da Crew de Análise")
    briefing_final: str = Field(default="", description="Output da Crew de Briefing")
    # Metadados
    timestamp: str = Field(
        default_factory=lambda: datetime.now().strftime("%Y-%m-%d %H:%M"),
    )
    total_tokens: int = Field(default=0, description="Tokens acumulados")
    crews_executadas: List[str] = Field(
        default_factory=list,
        description="Crews que já rodaram",
    )


# ============================================================
# 2. KNOWLEDGE — documentos internos da empresa
# ============================================================

KNOWLEDGE_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), "knowledge")
KNOWLEDGE_FILE = os.path.join(KNOWLEDGE_DIR, "estrategia_empresa.txt")

# Garante que o arquivo existe (criado pelo LB2, mas previne erro)
if not os.path.exists(KNOWLEDGE_FILE):
    os.makedirs(KNOWLEDGE_DIR, exist_ok=True)
    with open(KNOWLEDGE_FILE, "w", encoding="utf-8") as f:
        f.write("""
# Estratégia da Empresa — Documento Interno (Confidencial)

## Missão
Democratizar o acesso a automação inteligente para empresas mid-market
no Brasil, usando IA generativa como base tecnológica.

## Metas 2025
1. Atingir 150 clientes ativos (atual: 87)
2. Reduzir churn para < 3% (atual: 3.8%)
3. Lançar módulo de analytics preditivo
4. Expandir para mercado de e-commerce

## Restrições
- Budget de marketing: R$ 2M (total para o ano)
- Time de engenharia: 22 pessoas
- Runway: 18 meses (Série A de R$ 25M fechada em set/2024)
- Não competir em preço
- Não entrar em enterprise antes de 2026
""")


# ============================================================
# 3. FLOW — orquestra 3 Crews especializadas
# ============================================================

class FlowIntelligence(Flow[IntelligenceState]):
    """
    Pipeline de inteligência competitiva com 3 Crews.

    Fluxo:
        @start crew_pesquisa (Pesquisador + Coletor de Notícias)
            → @listen crew_analise (Analista + Scorer)
                → @listen crew_briefing (Redator + Revisor)
    """

    # --------------------------------------------------------
    # CREW 1: Pesquisa — coleta dados brutos
    # --------------------------------------------------------
    @start()
    def crew_pesquisa(self):
        """Crew de pesquisa: 2 agentes coletando dados de fontes diferentes."""
        print("\n" + "=" * 60)
        print("  CREW 1: PESQUISA")
        print(f"  Empresas: {', '.join(self.state.empresas)}")
        print("=" * 60)

        pesquisador = Agent(
            role="Pesquisador de Mercado",
            goal="Coletar dados completos sobre cada concorrente",
            backstory=(
                "Analista de inteligência competitiva com 8 anos no setor "
                "de tecnologia. Pesquisa cada empresa separadamente e "
                "organiza em fichas comparáveis."
            ),
            tools=[pesquisar_dados_mercado],
            llm=llm,
            verbose=True,
        )

        coletor_noticias = Agent(
            role="Coletor de Notícias",
            goal="Buscar notícias recentes do setor para contextualizar a análise",
            backstory=(
                "Jornalista de negócios especializado em tech. "
                "Foco em headlines que indicam movimentação estratégica: "
                "funding, parcerias, lançamentos, contratações."
            ),
            tools=[buscar_noticias],
            llm=llm,
            verbose=True,
        )

        empresas_str = ", ".join(self.state.empresas)

        tarefa_pesquisa = Task(
            description=(
                f"Use a ferramenta 'Pesquisar Dados de Mercado' para coletar "
                f"dados sobre CADA uma dessas empresas: {empresas_str}. "
                f"Pesquise cada empresa separadamente."
            ),
            expected_output=(
                f"Fichas comparativas em Markdown para {len(self.state.empresas)} "
                f"empresas. Cada ficha com: Segmento, Funding, Produtos, "
                f"Diferencial, Última Notícia."
            ),
            agent=pesquisador,
        )

        tarefa_noticias = Task(
            description=(
                "Busque as últimas notícias dos setores relevantes: "
                "'ia generativa' e 'e-commerce'. "
                "Use a ferramenta 'Buscar Notícias do Setor' para cada setor."
            ),
            expected_output=(
                "Compilado de notícias em Markdown, organizado por setor. "
                "Inclua data, fonte e título de cada notícia."
            ),
            agent=coletor_noticias,
        )

        crew = Crew(
            agents=[pesquisador, coletor_noticias],
            tasks=[tarefa_pesquisa, tarefa_noticias],
            process=Process.sequential,
            verbose=True,
        )

        resultado = crew.kickoff()

        # Acumula no state
        self.state.dados_pesquisa = resultado.raw
        self.state.crews_executadas.append("pesquisa")
        if resultado.token_usage:
            self.state.total_tokens += getattr(
                resultado.token_usage, "total_tokens", 0
            )

        print(f"\n✅ Crew Pesquisa concluída: {len(resultado.raw)} chars")
        return resultado.raw

    # --------------------------------------------------------
    # CREW 2: Análise — interpreta dados com contexto interno
    # --------------------------------------------------------
    @listen(crew_pesquisa)
    def crew_analise(self):
        """Crew de análise: 2 agentes com scoring e knowledge."""
        print("\n" + "=" * 60)
        print("  CREW 2: ANÁLISE ESTRATÉGICA")
        print("  (com Knowledge Source — documento de estratégia)")
        print("=" * 60)

        analista = Agent(
            role="Analista Estratégico",
            goal="Analisar concorrentes à luz da estratégia interna da empresa",
            backstory=(
                "Estrategista com 12 anos em consultoria de estratégia. "
                "Nunca analisa concorrentes no vácuo — sempre conecta com "
                "metas internas, budget e restrições. Produz análises "
                "SWOT focadas em ações concretas."
            ),
            llm=llm,
            verbose=True,
        )

        scorer = Agent(
            role="Analista Quantitativo",
            goal="Calcular scores comparativos para ranking de ameaças",
            backstory=(
                "Data analyst focado em métricas competitivas. "
                "Calcula scores objetivos e organiza rankings "
                "para priorização de atenção."
            ),
            tools=[calcular_score],
            llm=llm,
            verbose=True,
        )

        empresas_str = ", ".join(self.state.empresas)

        tarefa_scoring = Task(
            description=(
                f"Use a ferramenta 'Calcular Score Competitivo' para calcular "
                f"o score de CADA empresa: {empresas_str}. "
                f"Calcule cada empresa separadamente e monte um ranking."
            ),
            expected_output=(
                f"Ranking de ameaças em Markdown: tabela com empresa, score, "
                f"nível de ameaça (alto/médio/baixo). Ordenado do maior pro menor."
            ),
            agent=scorer,
        )

        tarefa_analise = Task(
            description=(
                f"Analise os concorrentes usando os dados da pesquisa e os scores. "
                f"IMPORTANTE: considere a estratégia interna da empresa — "
                f"nossas metas 2025, budget, restrições. "
                f"Dados da pesquisa:\n\n{self.state.dados_pesquisa}\n\n"
                f"Produza análise estratégica com recomendações concretas."
            ),
            expected_output=(
                "Análise estratégica em Markdown com seções: "
                "1. Panorama Competitivo (5 linhas), "
                "2. Ranking de Ameaças (tabela do scoring), "
                "3. Impacto nas Metas 2025 (por meta), "
                "4. Recomendações (5 ações com prazo e responsável)."
            ),
            agent=analista,
            context=[tarefa_scoring],
        )

        # Knowledge source — documento de estratégia
        knowledge_source = TextFileKnowledgeSource(
            file_paths=[KNOWLEDGE_FILE]
        )

        crew = Crew(
            agents=[scorer, analista],
            tasks=[tarefa_scoring, tarefa_analise],
            process=Process.sequential,
            verbose=True,
            memory=True,
            knowledge_sources=[knowledge_source],
        )

        resultado = crew.kickoff()

        self.state.analise_estrategica = resultado.raw
        self.state.crews_executadas.append("analise")
        if resultado.token_usage:
            self.state.total_tokens += getattr(
                resultado.token_usage, "total_tokens", 0
            )

        print(f"\n✅ Crew Análise concluída: {len(resultado.raw)} chars")
        return resultado.raw

    # --------------------------------------------------------
    # CREW 3: Briefing — consolida em entregável executivo
    # --------------------------------------------------------
    @listen(crew_analise)
    def crew_briefing(self):
        """Crew de briefing: redator + revisor com QA automatizado."""
        print("\n" + "=" * 60)
        print("  CREW 3: BRIEFING EXECUTIVO")
        print("  (Redator + Revisor com scorecard)")
        print("=" * 60)

        redator = Agent(
            role="Redator Executivo",
            goal="Produzir briefing executivo de 1 página para a diretoria",
            backstory=(
                "Comunicador executivo sênior. Transforma dados complexos "
                "em briefings de 1 página que a diretoria lê em 3 minutos. "
                "Tom direto, sem jargão, foco em decisões."
            ),
            llm=llm,
            verbose=True,
        )

        revisor = Agent(
            role="Revisor de Qualidade",
            goal="Garantir que o briefing atenda aos padrões da diretoria",
            backstory=(
                "QA Analyst com experiência em revisão de deliverables "
                "corporativos. Avalia cada briefing contra 5 critérios: "
                "completude, clareza, acionabilidade, consistência e concisão. "
                "Se a nota for menor que 7, lista melhorias obrigatórias."
            ),
            llm=llm,
            verbose=True,
        )

        tarefa_briefing = Task(
            description=(
                f"Consolide toda a inteligência competitiva em um briefing "
                f"executivo de 1 página para a diretoria.\n\n"
                f"DADOS DA PESQUISA:\n{self.state.dados_pesquisa}\n\n"
                f"ANÁLISE ESTRATÉGICA:\n{self.state.analise_estrategica}\n\n"
                f"O briefing deve ser direto, sem introdução genérica. "
                f"Comece pela conclusão principal."
            ),
            expected_output=(
                "Briefing executivo em Markdown, máximo 1 página. Seções: "
                "Conclusão Principal (2 linhas em negrito), "
                "Dashboard Competitivo (tabela: empresa, score, ameaça), "
                "Top 3 Riscos, "
                "Top 3 Oportunidades, "
                "Decisões Necessárias (3 itens com prazo). "
                "Tom: executivo, direto, sem jargão técnico."
            ),
            agent=redator,
        )

        tarefa_revisao = Task(
            description=(
                "Revise o briefing executivo contra 5 critérios: "
                "completude, clareza, acionabilidade, consistência e concisão. "
                "Dê uma nota de 1-10 para cada critério. "
                "Se a nota final for >= 7, aprove. Se < 7, liste melhorias."
            ),
            expected_output=(
                "Scorecard em Markdown: "
                "Tabela com 5 critérios e notas (1-10), "
                "Nota Final (média), "
                "Veredicto: APROVADO ou MELHORIAS NECESSÁRIAS. "
                "Se APROVADO, inclua o briefing original abaixo do scorecard. "
                "Se MELHORIAS, liste os itens a corrigir."
            ),
            agent=revisor,
            context=[tarefa_briefing],
        )

        crew = Crew(
            agents=[redator, revisor],
            tasks=[tarefa_briefing, tarefa_revisao],
            process=Process.sequential,
            verbose=True,
        )

        resultado = crew.kickoff()

        self.state.briefing_final = resultado.raw
        self.state.crews_executadas.append("briefing")
        if resultado.token_usage:
            self.state.total_tokens += getattr(
                resultado.token_usage, "total_tokens", 0
            )

        print(f"\n✅ Crew Briefing concluída: {len(resultado.raw)} chars")
        return resultado.raw


# ============================================================
# 4. EXECUÇÃO
# ============================================================

if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(
        description="Flow com múltiplas Crews — Inteligência Competitiva"
    )
    parser.add_argument(
        "--empresas",
        default="TechNova AI,DataPulse,AgentForge",
        help="Empresas separadas por vírgula",
    )
    args = parser.parse_args()

    os.makedirs("outputs", exist_ok=True)

    empresas = [e.strip() for e in args.empresas.split(",")]

    print("=" * 60)
    print("  FLOW DE INTELIGÊNCIA COMPETITIVA")
    print(f"  Empresas: {', '.join(empresas)}")
    print("  Pipeline: Crew Pesquisa → Crew Análise → Crew Briefing")
    print("=" * 60)

    # Cria e executa o Flow
    flow = FlowIntelligence()
    flow.state.empresas = empresas
    resultado = flow.kickoff()

    # Salva output final
    filename = "outputs/lb3_intelligence_briefing.md"
    with open(filename, "w", encoding="utf-8") as f:
        f.write("# Intelligence Briefing — Análise Competitiva\n\n")
        f.write(f"**Data:** {flow.state.timestamp}\n")
        f.write(f"**Empresas:** {', '.join(flow.state.empresas)}\n")
        f.write(f"**Crews executadas:** {' → '.join(flow.state.crews_executadas)}\n")
        f.write(f"**Tokens totais:** {flow.state.total_tokens}\n\n")
        f.write("---\n\n")
        f.write("## Briefing Final\n\n")
        f.write(flow.state.briefing_final)
        f.write("\n\n---\n\n")
        f.write("## Análise Estratégica Completa\n\n")
        f.write(flow.state.analise_estrategica)

    # Resumo
    print("\n" + "=" * 60)
    print("  RESULTADO DO FLOW")
    print("=" * 60)
    print(f"  Empresas:     {', '.join(flow.state.empresas)}")
    print(f"  Crews:        {' → '.join(flow.state.crews_executadas)}")
    print(f"  Tokens:       {flow.state.total_tokens}")
    print(f"  Output:       {filename}")
    print("=" * 60)
