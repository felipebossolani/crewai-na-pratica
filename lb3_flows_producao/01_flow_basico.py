"""
LB3 — Cap 3.2: Anatomia de um Flow
====================================
Demo: Flow básico com @start, @listen, @router e state tipado.

Demonstra:
- Estrutura de um Flow: classe com métodos decorados
- @start(): ponto de entrada — inicia o pipeline
- @listen(): reage a eventos de métodos anteriores
- @router(): branching condicional — decide o caminho
- State tipado com Pydantic (vs dicionário solto)

Cenário: Pipeline de triagem de concorrentes.
O Flow recebe uma empresa, pesquisa, avalia a ameaça e
decide se gera alerta urgente ou relatório padrão.

Execução:
    python lb3_flows_producao/01_flow_basico.py
    python lb3_flows_producao/01_flow_basico.py --empresa DataPulse
    python lb3_flows_producao/01_flow_basico.py --empresa AgentForge
"""

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from crewai.flow.flow import Flow, listen, start, router
from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime

from config import llm
from crewai import Agent, Task, Crew, Process
from lb2_crews_avancadas.tools_lb2 import pesquisar_dados_mercado, calcular_score


# ============================================================
# 1. STATE — estado tipado com Pydantic
# ============================================================
# Em vez de dicionários soltos (KeyError às 2 da manhã),
# usamos Pydantic para validação automática e autocomplete na IDE.

class TriagemState(BaseModel):
    """Estado tipado do Flow de triagem.

    Cada campo é validado automaticamente. Se o score vier como
    string em vez de int, Pydantic rejeita com mensagem clara.
    """
    empresa: str = Field(default="TechNova AI", description="Empresa a avaliar")
    dados_brutos: str = Field(default="", description="Dados coletados da pesquisa")
    score: int = Field(default=0, description="Score competitivo 0-100")
    nivel_ameaca: str = Field(default="", description="alto | medio | baixo")
    resultado_final: str = Field(default="", description="Output final do pipeline")
    timestamp: str = Field(
        default_factory=lambda: datetime.now().strftime("%Y-%m-%d %H:%M"),
        description="Quando o flow iniciou",
    )


# ============================================================
# 2. FLOW — pipeline de triagem com 4 etapas
# ============================================================

class FlowTriagem(Flow[TriagemState]):
    """
    Pipeline de triagem de concorrentes.

    Fluxo:
        @start pesquisar
            → @listen avaliar_ameaca
                → @router decidir_rota
                    → @listen gerar_alerta_urgente  (score >= 70)
                    → @listen gerar_relatorio_padrao (score < 70)
    """

    # --------------------------------------------------------
    # ETAPA 1: @start — ponto de entrada do Flow
    # --------------------------------------------------------
    @start()
    def pesquisar(self):
        """Coleta dados sobre o concorrente usando um Agent."""
        print(f"\n🔍 [ETAPA 1] Pesquisando: {self.state.empresa}")
        print("-" * 50)

        pesquisador = Agent(
            role="Pesquisador de Mercado",
            goal=f"Coletar dados completos sobre {self.state.empresa}",
            backstory=(
                "Analista de inteligência competitiva com foco em "
                "dados estruturados. Sempre pesquisa usando as tools "
                "disponíveis e organiza os resultados de forma clara."
            ),
            tools=[pesquisar_dados_mercado],
            llm=llm,
            verbose=True,
        )

        tarefa = Task(
            description=(
                f"Use a ferramenta 'Pesquisar Dados de Mercado' para coletar "
                f"informações sobre {self.state.empresa}. "
                f"Retorne APENAS os dados coletados, sem análise."
            ),
            expected_output=(
                "Ficha do concorrente em Markdown com: "
                "Segmento, Funding, Produtos, Diferencial, Última Notícia."
            ),
            agent=pesquisador,
        )

        crew = Crew(
            agents=[pesquisador],
            tasks=[tarefa],
            process=Process.sequential,
            verbose=True,
        )

        resultado = crew.kickoff()
        self.state.dados_brutos = resultado.raw
        print(f"\n✅ Dados coletados: {len(resultado.raw)} caracteres")
        return resultado.raw

    # --------------------------------------------------------
    # ETAPA 2: @listen — reage ao output da pesquisa
    # --------------------------------------------------------
    @listen(pesquisar)
    def avaliar_ameaca(self):
        """Avalia o nível de ameaça usando scoring quantitativo."""
        print(f"\n📊 [ETAPA 2] Avaliando ameaça: {self.state.empresa}")
        print("-" * 50)

        avaliador = Agent(
            role="Analista Quantitativo",
            goal=f"Calcular o score competitivo de {self.state.empresa}",
            backstory=(
                "Especialista em análise quantitativa de concorrentes. "
                "Usa ferramentas de scoring para produzir avaliações "
                "objetivas e numéricas. Sem subjetividade."
            ),
            tools=[calcular_score],
            llm=llm,
            verbose=True,
        )

        tarefa = Task(
            description=(
                f"Use a ferramenta 'Calcular Score Competitivo' para avaliar "
                f"{self.state.empresa} nos critérios: produto, mercado, time, funding. "
                f"Retorne APENAS o score final numérico (ex: 78)."
            ),
            expected_output=(
                "Score final como número inteiro entre 0 e 100. "
                "Exemplo: 78"
            ),
            agent=avaliador,
        )

        crew = Crew(
            agents=[avaliador],
            tasks=[tarefa],
            process=Process.sequential,
            verbose=True,
        )

        resultado = crew.kickoff()

        # Extrai score numérico do output
        output = resultado.raw
        try:
            score = int("".join(c for c in output if c.isdigit())[:3])
            score = min(score, 100)
        except ValueError:
            score = 50  # fallback

        self.state.score = score
        self.state.nivel_ameaca = (
            "alto" if score >= 70 else "medio" if score >= 50 else "baixo"
        )

        print(f"\n📊 Score: {self.state.score}/100")
        print(f"🎯 Nível de ameaça: {self.state.nivel_ameaca}")
        return self.state.nivel_ameaca

    # --------------------------------------------------------
    # ETAPA 3: @router — decide o caminho com base no score
    # --------------------------------------------------------
    @router(avaliar_ameaca)
    def decidir_rota(self):
        """Branching condicional: alerta urgente ou relatório padrão."""
        print(f"\n🔀 [ETAPA 3] Router decidindo rota...")
        print(f"   Score: {self.state.score} | Nível: {self.state.nivel_ameaca}")

        if self.state.nivel_ameaca == "alto":
            print("   → Rota: ALERTA URGENTE 🚨")
            return "alerta_urgente"
        else:
            print("   → Rota: Relatório padrão 📋")
            return "relatorio_padrao"

    # --------------------------------------------------------
    # ETAPA 4A: Rota "alerta_urgente" — ameaça alta
    # --------------------------------------------------------
    @listen("alerta_urgente")
    def gerar_alerta_urgente(self):
        """Gera alerta urgente para a diretoria."""
        print(f"\n🚨 [ETAPA 4A] Gerando ALERTA URGENTE")
        print("-" * 50)

        redator = Agent(
            role="Redator de Alertas Estratégicos",
            goal="Gerar alerta urgente e acionável para a diretoria",
            backstory=(
                "Comunicador executivo especializado em alertas de risco. "
                "Escreve de forma direta, sem rodeios. Cada alerta tem "
                "ameaça, impacto e ações imediatas com prazo de 48h."
            ),
            llm=llm,
            verbose=True,
        )

        tarefa = Task(
            description=(
                f"Gere um ALERTA URGENTE sobre {self.state.empresa} "
                f"(score: {self.state.score}/100, ameaça ALTA). "
                f"Use estes dados:\n\n{self.state.dados_brutos}\n\n"
                f"O alerta deve ter: ameaça (2 linhas), impacto no nosso negócio "
                f"(3 linhas), e 3 ações imediatas para os próximos 48 horas."
            ),
            expected_output=(
                "Alerta em Markdown com seções: "
                "🚨 ALERTA COMPETITIVO (título), "
                "Ameaça (2 linhas), "
                "Impacto (3 linhas), "
                "Ações Imediatas (3 itens com prazo de 48h)."
            ),
            agent=redator,
        )

        crew = Crew(
            agents=[redator],
            tasks=[tarefa],
            process=Process.sequential,
            verbose=True,
        )

        resultado = crew.kickoff()
        self.state.resultado_final = resultado.raw
        return resultado.raw

    # --------------------------------------------------------
    # ETAPA 4B: Rota "relatorio_padrao" — ameaça média/baixa
    # --------------------------------------------------------
    @listen("relatorio_padrao")
    def gerar_relatorio_padrao(self):
        """Gera relatório de monitoramento padrão."""
        print(f"\n📋 [ETAPA 4B] Gerando relatório padrão")
        print("-" * 50)

        redator = Agent(
            role="Redator de Relatórios",
            goal="Gerar relatório de monitoramento conciso e informativo",
            backstory=(
                "Redator de relatórios de inteligência competitiva. "
                "Tom neutro, foco em fatos. Relatórios curtos e estruturados "
                "para revisão mensal."
            ),
            llm=llm,
            verbose=True,
        )

        tarefa = Task(
            description=(
                f"Gere relatório de monitoramento sobre {self.state.empresa} "
                f"(score: {self.state.score}/100, ameaça {self.state.nivel_ameaca}). "
                f"Use estes dados:\n\n{self.state.dados_brutos}\n\n"
                f"Tom neutro, foco em fatos relevantes para revisão mensal."
            ),
            expected_output=(
                "Relatório em Markdown: "
                "Título, Resumo (3 linhas), Dados-chave (tabela), "
                "Status (monitorar / nenhuma ação). Máximo 1 página."
            ),
            agent=redator,
        )

        crew = Crew(
            agents=[redator],
            tasks=[tarefa],
            process=Process.sequential,
            verbose=True,
        )

        resultado = crew.kickoff()
        self.state.resultado_final = resultado.raw
        return resultado.raw


# ============================================================
# 3. EXECUÇÃO
# ============================================================

if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description="Flow básico — triagem de concorrentes")
    parser.add_argument(
        "--empresa",
        default="TechNova AI",
        help="Empresa a avaliar (TechNova AI, DataPulse, AgentForge)",
    )
    args = parser.parse_args()

    os.makedirs("outputs", exist_ok=True)

    print("=" * 60)
    print("  FLOW DE TRIAGEM — Inteligência Competitiva")
    print(f"  Empresa: {args.empresa}")
    print("  Etapas: pesquisar → avaliar → router → alerta/relatório")
    print("=" * 60)

    # Cria e executa o Flow
    flow = FlowTriagem()
    flow.state.empresa = args.empresa
    resultado = flow.kickoff()

    # Salva output
    sufixo = "alerta" if flow.state.nivel_ameaca == "alto" else "relatorio"
    filename = f"outputs/lb3_triagem_{args.empresa.lower().replace(' ', '_')}_{sufixo}.md"
    with open(filename, "w", encoding="utf-8") as f:
        f.write(f"# Triagem: {args.empresa}\n\n")
        f.write(f"**Score:** {flow.state.score}/100 | ")
        f.write(f"**Ameaça:** {flow.state.nivel_ameaca} | ")
        f.write(f"**Rota:** {sufixo}\n\n---\n\n")
        f.write(flow.state.resultado_final)

    # Resumo final
    print("\n" + "=" * 60)
    print("  RESULTADO DO FLOW")
    print("=" * 60)
    print(f"  Empresa:     {flow.state.empresa}")
    print(f"  Score:       {flow.state.score}/100")
    print(f"  Ameaça:      {flow.state.nivel_ameaca}")
    print(f"  Rota:        {sufixo}")
    print(f"  Timestamp:   {flow.state.timestamp}")
    print(f"  Output:      {filename}")
    print("=" * 60)
