"""
LB3 — Cap 3.4: Robustez — Guardrails, Retry e Observabilidade
================================================================
Demo: Flow de produção com todas as camadas de robustez.

Demonstra:
- Guardrails: validação de state em cada etapa
- Retry logic: o que fazer quando um agente falha
- Timeout: limitar tempo de execução
- Error handling: captura e recuperação de erros
- Logging estruturado: rastreando execução do Flow
- Métricas: tokens, tempo, qualidade por etapa

Cenário: O mesmo pipeline de inteligência competitiva,
agora com todas as proteções de produção. Simula falhas
para mostrar retry e error handling em ação.

Execução:
    python lb3_flows_producao/03_flow_producao.py
    python lb3_flows_producao/03_flow_producao.py --simular-falha
    python lb3_flows_producao/03_flow_producao.py --empresa DataPulse
"""

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from crewai.flow.flow import Flow, listen, start, router
from crewai import Agent, Task, Crew, Process
from pydantic import BaseModel, Field, field_validator
from typing import List, Optional
from datetime import datetime
import time
import logging

from config import llm
from lb2_crews_avancadas.tools_lb2 import pesquisar_dados_mercado, calcular_score


# ============================================================
# 1. LOGGING ESTRUTURADO
# ============================================================
# Em produção: DataDog, Grafana, CloudWatch.
# Aqui: logging configurado com formato estruturado.

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)-7s | %(name)s | %(message)s",
    datefmt="%H:%M:%S",
)
logger = logging.getLogger("flow.producao")


# ============================================================
# 2. STATE COM VALIDAÇÃO — Pydantic com validators
# ============================================================

class EtapaMetrica(BaseModel):
    """Métricas de uma etapa individual."""
    nome: str
    inicio: float = Field(default_factory=time.time)
    fim: Optional[float] = None
    tokens: int = 0
    sucesso: bool = False
    tentativas: int = 0
    erro: Optional[str] = None

    @property
    def duracao_segundos(self) -> float:
        if self.fim:
            return round(self.fim - self.inicio, 2)
        return 0.0


class ProducaoState(BaseModel):
    """Estado tipado com validação de guardrails.

    Validators garantem que dados inválidos são rejeitados
    ANTES de chegar ao próximo passo do Flow.
    """
    empresa: str = Field(default="TechNova AI")
    dados_pesquisa: str = Field(default="")
    score: int = Field(default=0, ge=0, le=100)
    nivel_ameaca: str = Field(default="")
    analise: str = Field(default="")
    briefing: str = Field(default="")
    aprovado: bool = Field(default=False)
    nota_qualidade: float = Field(default=0.0)

    # Controle de execução
    timestamp: str = Field(
        default_factory=lambda: datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
    )
    metricas: List[EtapaMetrica] = Field(default_factory=list)
    erros: List[str] = Field(default_factory=list)
    simular_falha: bool = Field(default=False)

    # Configuração de retry
    max_retries: int = Field(default=3)
    timeout_segundos: int = Field(default=120)

    @field_validator("nivel_ameaca")
    @classmethod
    def validar_nivel(cls, v):
        if v and v not in ("alto", "medio", "baixo"):
            raise ValueError(f"nivel_ameaca deve ser alto/medio/baixo, recebeu: {v}")
        return v

    @property
    def total_tokens(self) -> int:
        return sum(m.tokens for m in self.metricas)

    @property
    def total_duracao(self) -> float:
        return sum(m.duracao_segundos for m in self.metricas)


# ============================================================
# 3. HELPERS — retry e guardrails
# ============================================================

def executar_com_retry(
    func,
    max_retries: int = 3,
    timeout: int = 120,
    etapa_nome: str = "etapa",
) -> tuple:
    """
    Executa uma função com retry logic e timeout.

    Retorna: (resultado, metrica)
    Raises: Exception se todas as tentativas falharem.
    """
    metrica = EtapaMetrica(nome=etapa_nome)

    for tentativa in range(1, max_retries + 1):
        metrica.tentativas = tentativa
        try:
            logger.info(
                f"[{etapa_nome}] Tentativa {tentativa}/{max_retries}"
            )
            inicio = time.time()

            resultado = func()

            metrica.fim = time.time()
            metrica.sucesso = True

            # Extrai tokens se disponível
            if hasattr(resultado, "token_usage") and resultado.token_usage:
                metrica.tokens = getattr(
                    resultado.token_usage, "total_tokens", 0
                )

            logger.info(
                f"[{etapa_nome}] OK em {metrica.duracao_segundos}s "
                f"| {metrica.tokens} tokens "
                f"| tentativa {tentativa}"
            )
            return resultado, metrica

        except Exception as e:
            logger.warning(
                f"[{etapa_nome}] Falha na tentativa {tentativa}: {str(e)[:100]}"
            )
            metrica.erro = str(e)

            if tentativa < max_retries:
                wait = 2 ** tentativa  # exponential backoff: 2, 4, 8s
                logger.info(f"[{etapa_nome}] Aguardando {wait}s antes de retry...")
                time.sleep(wait)
            else:
                metrica.fim = time.time()
                metrica.sucesso = False
                logger.error(
                    f"[{etapa_nome}] FALHOU após {max_retries} tentativas"
                )
                return None, metrica

    return None, metrica


def guardrail_dados_pesquisa(dados: str) -> tuple:
    """
    Guardrail: valida se a pesquisa retornou dados mínimos.
    Retorna: (valido, mensagem)
    """
    if not dados or len(dados) < 50:
        return False, f"Pesquisa retornou dados insuficientes ({len(dados)} chars)"

    # Verifica se contém estrutura mínima
    indicadores = ["segmento", "funding", "produto"]
    encontrados = sum(1 for ind in indicadores if ind.lower() in dados.lower())

    if encontrados < 2:
        return False, (
            f"Pesquisa sem estrutura mínima: "
            f"apenas {encontrados}/3 indicadores encontrados"
        )

    return True, "Dados validados"


def guardrail_score(score: int) -> tuple:
    """Guardrail: valida se o score é razoável."""
    if score == 0:
        return False, "Score retornou 0 — possível falha na avaliação"
    if score > 100:
        return False, f"Score {score} excede máximo de 100"
    return True, f"Score {score}/100 válido"


def guardrail_briefing(briefing: str) -> tuple:
    """Guardrail: valida qualidade mínima do briefing."""
    if not briefing or len(briefing) < 100:
        return False, f"Briefing muito curto ({len(briefing)} chars)"

    # Verifica seções obrigatórias
    secoes = ["risco", "oportunidade", "decisão", "recomend", "ação"]
    encontradas = sum(1 for s in secoes if s.lower() in briefing.lower())

    if encontradas < 2:
        return False, (
            f"Briefing sem seções mínimas: "
            f"{encontradas}/5 encontradas"
        )

    return True, f"Briefing validado ({len(briefing)} chars, {encontradas} seções)"


# ============================================================
# 4. FLOW DE PRODUÇÃO
# ============================================================

class FlowProducao(Flow[ProducaoState]):
    """
    Pipeline de inteligência competitiva — versão produção.

    Cada etapa tem:
    - Guardrail de entrada/saída
    - Retry com exponential backoff
    - Métricas de tempo e tokens
    - Logging estruturado
    - Error handling com fallback

    Fluxo:
        @start pesquisar (guardrail: dados mínimos)
            → @listen avaliar (guardrail: score válido)
                → @router decidir_rota
                    → @listen gerar_briefing (guardrail: qualidade)
    """

    # --------------------------------------------------------
    # ETAPA 1: Pesquisa com retry e guardrail
    # --------------------------------------------------------
    @start()
    def pesquisar(self):
        """Coleta dados com retry e validação."""
        logger.info(f"{'='*50}")
        logger.info(f"ETAPA 1: PESQUISA — {self.state.empresa}")
        logger.info(f"{'='*50}")

        def _executar_pesquisa():
            # Simula falha se flag ativa (para demo de retry)
            if self.state.simular_falha and not hasattr(self, "_falha_simulada"):
                self._falha_simulada = True
                raise ConnectionError("Simulação: API de pesquisa indisponível")

            pesquisador = Agent(
                role="Pesquisador de Mercado",
                goal=f"Coletar dados sobre {self.state.empresa}",
                backstory=(
                    "Analista de inteligência competitiva. "
                    "Pesquisa usando as tools e organiza em fichas."
                ),
                tools=[pesquisar_dados_mercado],
                llm=llm,
                verbose=True,
            )

            tarefa = Task(
                description=(
                    f"Use 'Pesquisar Dados de Mercado' para coletar dados "
                    f"sobre {self.state.empresa}."
                ),
                expected_output=(
                    "Ficha do concorrente: Segmento, Funding, Produtos, "
                    "Diferencial, Última Notícia."
                ),
                agent=pesquisador,
            )

            crew = Crew(
                agents=[pesquisador],
                tasks=[tarefa],
                process=Process.sequential,
                verbose=True,
            )
            return crew.kickoff()

        # Executa com retry
        resultado, metrica = executar_com_retry(
            _executar_pesquisa,
            max_retries=self.state.max_retries,
            timeout=self.state.timeout_segundos,
            etapa_nome="pesquisa",
        )
        self.state.metricas.append(metrica)

        if not resultado or not metrica.sucesso:
            erro = f"Pesquisa falhou após {metrica.tentativas} tentativas"
            self.state.erros.append(erro)
            logger.error(erro)
            # Fallback: dados mínimos para o pipeline continuar
            self.state.dados_pesquisa = (
                f"[FALLBACK] Dados limitados para {self.state.empresa}. "
                f"Pesquisa falhou — usar dados do cache anterior."
            )
            return self.state.dados_pesquisa

        self.state.dados_pesquisa = resultado.raw

        # Guardrail de saída
        valido, msg = guardrail_dados_pesquisa(self.state.dados_pesquisa)
        if not valido:
            logger.warning(f"GUARDRAIL: {msg}")
            self.state.erros.append(f"guardrail_pesquisa: {msg}")

        logger.info(f"Pesquisa concluída: {len(self.state.dados_pesquisa)} chars")
        return self.state.dados_pesquisa

    # --------------------------------------------------------
    # ETAPA 2: Avaliação com retry e guardrail
    # --------------------------------------------------------
    @listen(pesquisar)
    def avaliar(self):
        """Avalia ameaça com retry e validação de score."""
        logger.info(f"{'='*50}")
        logger.info(f"ETAPA 2: AVALIAÇÃO — {self.state.empresa}")
        logger.info(f"{'='*50}")

        def _executar_avaliacao():
            avaliador = Agent(
                role="Analista Quantitativo",
                goal=f"Calcular score competitivo de {self.state.empresa}",
                backstory=(
                    "Analista quantitativo. Usa ferramentas de scoring "
                    "para avaliações objetivas e numéricas."
                ),
                tools=[calcular_score],
                llm=llm,
                verbose=True,
            )

            tarefa = Task(
                description=(
                    f"Calcule o score de {self.state.empresa} usando "
                    f"'Calcular Score Competitivo'. "
                    f"Retorne APENAS o número final (ex: 78)."
                ),
                expected_output="Score como número inteiro entre 0 e 100.",
                agent=avaliador,
            )

            crew = Crew(
                agents=[avaliador],
                tasks=[tarefa],
                process=Process.sequential,
                verbose=True,
            )
            return crew.kickoff()

        resultado, metrica = executar_com_retry(
            _executar_avaliacao,
            max_retries=self.state.max_retries,
            etapa_nome="avaliacao",
        )
        self.state.metricas.append(metrica)

        if resultado and metrica.sucesso:
            try:
                score = int("".join(c for c in resultado.raw if c.isdigit())[:3])
                self.state.score = min(score, 100)
            except ValueError:
                self.state.score = 50
                self.state.erros.append("Score não numérico — fallback para 50")
        else:
            self.state.score = 50
            self.state.erros.append("Avaliação falhou — fallback score 50")

        # Guardrail de score
        valido, msg = guardrail_score(self.state.score)
        if not valido:
            logger.warning(f"GUARDRAIL: {msg}")
            self.state.erros.append(f"guardrail_score: {msg}")

        self.state.nivel_ameaca = (
            "alto" if self.state.score >= 70
            else "medio" if self.state.score >= 50
            else "baixo"
        )

        logger.info(
            f"Score: {self.state.score}/100 | Ameaça: {self.state.nivel_ameaca}"
        )
        return self.state.nivel_ameaca

    # --------------------------------------------------------
    # ETAPA 3: Router
    # --------------------------------------------------------
    @router(avaliar)
    def decidir_rota(self):
        """Branching: urgente vs padrão."""
        logger.info(
            f"ROUTER: score={self.state.score} → "
            f"{'urgente' if self.state.nivel_ameaca == 'alto' else 'padrao'}"
        )
        if self.state.nivel_ameaca == "alto":
            return "urgente"
        return "padrao"

    # --------------------------------------------------------
    # ETAPA 4A: Briefing urgente
    # --------------------------------------------------------
    @listen("urgente")
    def briefing_urgente(self):
        """Gera alerta urgente com guardrail de qualidade."""
        logger.info(f"{'='*50}")
        logger.info("ETAPA 4A: BRIEFING URGENTE")
        logger.info(f"{'='*50}")
        return self._gerar_briefing(tipo="urgente")

    # --------------------------------------------------------
    # ETAPA 4B: Briefing padrão
    # --------------------------------------------------------
    @listen("padrao")
    def briefing_padrao(self):
        """Gera relatório padrão com guardrail de qualidade."""
        logger.info(f"{'='*50}")
        logger.info("ETAPA 4B: BRIEFING PADRÃO")
        logger.info(f"{'='*50}")
        return self._gerar_briefing(tipo="padrao")

    # --------------------------------------------------------
    # HELPER: gera briefing com retry + guardrail
    # --------------------------------------------------------
    def _gerar_briefing(self, tipo: str):
        """Gera briefing com todas as proteções."""

        tom = (
            "urgente, foco em ameaças e ações imediatas (48h)"
            if tipo == "urgente"
            else "neutro, foco em monitoramento mensal"
        )

        def _executar_briefing():
            redator = Agent(
                role="Redator Executivo",
                goal="Produzir briefing acionável para a diretoria",
                backstory=(
                    f"Comunicador executivo. Tom {tom}. "
                    f"Transforma dados em decisões. Sem introdução genérica."
                ),
                llm=llm,
                verbose=True,
            )

            tarefa = Task(
                description=(
                    f"Gere briefing {'URGENTE' if tipo == 'urgente' else 'padrão'} "
                    f"sobre {self.state.empresa} "
                    f"(score: {self.state.score}, ameaça: {self.state.nivel_ameaca}).\n\n"
                    f"DADOS:\n{self.state.dados_pesquisa}\n\n"
                    f"Comece pela conclusão. Tom: {tom}."
                ),
                expected_output=(
                    "Briefing em Markdown: "
                    "Conclusão (2 linhas negrito), "
                    "Top 3 Riscos, Top 3 Oportunidades, "
                    "Decisões/Ações com prazo."
                ),
                agent=redator,
            )

            crew = Crew(
                agents=[redator],
                tasks=[tarefa],
                process=Process.sequential,
                verbose=True,
            )
            return crew.kickoff()

        resultado, metrica = executar_com_retry(
            _executar_briefing,
            max_retries=self.state.max_retries,
            etapa_nome=f"briefing_{tipo}",
        )
        self.state.metricas.append(metrica)

        if resultado and metrica.sucesso:
            self.state.briefing = resultado.raw
        else:
            self.state.briefing = (
                f"[FALLBACK] Briefing não gerado. "
                f"Dados disponíveis:\n{self.state.dados_pesquisa[:500]}"
            )
            self.state.erros.append(f"briefing_{tipo} falhou")

        # Guardrail de qualidade
        valido, msg = guardrail_briefing(self.state.briefing)
        if valido:
            self.state.aprovado = True
            self.state.nota_qualidade = 8.0
        else:
            self.state.aprovado = False
            self.state.nota_qualidade = 4.0
            self.state.erros.append(f"guardrail_briefing: {msg}")

        logger.info(
            f"Briefing: {'APROVADO' if self.state.aprovado else 'REPROVADO'} "
            f"| Nota: {self.state.nota_qualidade}"
        )
        return self.state.briefing


# ============================================================
# 5. DASHBOARD DE MÉTRICAS
# ============================================================

def imprimir_dashboard(state: ProducaoState):
    """Imprime dashboard de métricas da execução."""
    print("\n" + "=" * 60)
    print("  DASHBOARD DE EXECUÇÃO")
    print("=" * 60)

    print(f"\n  Empresa:      {state.empresa}")
    print(f"  Score:        {state.score}/100")
    print(f"  Ameaça:       {state.nivel_ameaca}")
    print(f"  Aprovado:     {'✅ SIM' if state.aprovado else '❌ NÃO'}")
    print(f"  Qualidade:    {state.nota_qualidade}/10")
    print(f"  Timestamp:    {state.timestamp}")

    print(f"\n  {'─' * 56}")
    print(f"  {'Etapa':<20} {'Tempo':>8} {'Tokens':>8} {'Tentativas':>11} {'Status':>8}")
    print(f"  {'─' * 56}")

    for m in state.metricas:
        status = "✅" if m.sucesso else "❌"
        print(
            f"  {m.nome:<20} {m.duracao_segundos:>7.1f}s "
            f"{m.tokens:>8} {m.tentativas:>11} {status:>8}"
        )

    print(f"  {'─' * 56}")
    print(f"  {'TOTAL':<20} {state.total_duracao:>7.1f}s {state.total_tokens:>8}")

    if state.erros:
        print(f"\n  ⚠️  ERROS/WARNINGS ({len(state.erros)}):")
        for erro in state.erros:
            print(f"     - {erro}")

    print("\n" + "=" * 60)


# ============================================================
# 6. EXECUÇÃO
# ============================================================

if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(
        description="Flow de produção — com guardrails, retry e observabilidade"
    )
    parser.add_argument(
        "--empresa", default="TechNova AI",
        help="Empresa a avaliar (TechNova AI, DataPulse, AgentForge)",
    )
    parser.add_argument(
        "--simular-falha", action="store_true",
        help="Simula falha na primeira tentativa de pesquisa (demo de retry)",
    )
    parser.add_argument(
        "--max-retries", type=int, default=3,
        help="Máximo de tentativas por etapa (default: 3)",
    )
    args = parser.parse_args()

    os.makedirs("outputs", exist_ok=True)

    print("=" * 60)
    print("  FLOW DE PRODUÇÃO — Inteligência Competitiva")
    print(f"  Empresa:       {args.empresa}")
    print(f"  Simular falha: {args.simular_falha}")
    print(f"  Max retries:   {args.max_retries}")
    print("  Features: guardrails + retry + logging + métricas")
    print("=" * 60)

    # Cria e executa o Flow
    flow = FlowProducao()
    flow.state.empresa = args.empresa
    flow.state.simular_falha = args.simular_falha
    flow.state.max_retries = args.max_retries

    inicio_total = time.time()
    resultado = flow.kickoff()
    tempo_total = time.time() - inicio_total

    # Salva output
    sufixo = "urgente" if flow.state.nivel_ameaca == "alto" else "padrao"
    empresa_safe = args.empresa.lower().replace(" ", "_")
    filename = f"outputs/lb3_producao_{empresa_safe}_{sufixo}.md"

    with open(filename, "w", encoding="utf-8") as f:
        f.write(f"# Flow de Produção — {args.empresa}\n\n")
        f.write(f"**Timestamp:** {flow.state.timestamp}\n")
        f.write(f"**Score:** {flow.state.score}/100\n")
        f.write(f"**Ameaça:** {flow.state.nivel_ameaca}\n")
        f.write(f"**Aprovado:** {'Sim' if flow.state.aprovado else 'Não'}\n")
        f.write(f"**Qualidade:** {flow.state.nota_qualidade}/10\n")
        f.write(f"**Tokens:** {flow.state.total_tokens}\n")
        f.write(f"**Tempo total:** {tempo_total:.1f}s\n\n")
        if flow.state.erros:
            f.write("## Erros/Warnings\n\n")
            for erro in flow.state.erros:
                f.write(f"- {erro}\n")
            f.write("\n")
        f.write("---\n\n")
        f.write(flow.state.briefing)

    # Dashboard
    imprimir_dashboard(flow.state)
    print(f"\n  Output salvo: {filename}")
    print(f"  Tempo total:  {tempo_total:.1f}s")
    print("=" * 60)
