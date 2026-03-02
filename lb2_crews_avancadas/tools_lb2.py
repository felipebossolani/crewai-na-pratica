"""
Tools do LB2 — Inteligência Competitiva (versão expandida)
============================================================
Evolução das tools do LB1. Inclui:
- Tools do LB1: pesquisar_dados_mercado + GerarRelatorioTool
- NOVAS: buscar_noticias, ScoreCompetitivoTool, consultar_base_mcp

Demonstra os 3 padrões de criação de tools no CrewAI:
1. @tool decorator — rápido, ideal para prototipagem
2. BaseTool class — Pydantic validation, ideal para produção
3. Pattern MCP — conexão com servidores externos (simulado)
"""

from crewai.tools import tool, BaseTool
from pydantic import BaseModel, Field
from typing import Type
from datetime import datetime


# ============================================================
# TOOL 1: Pesquisar Dados de Mercado (@tool — herdada do LB1)
# ============================================================

@tool("Pesquisar Dados de Mercado")
def pesquisar_dados_mercado(empresa: str) -> str:
    """
    Pesquisa dados públicos de mercado sobre uma empresa.
    Retorna informações como segmento, fundação, funding e produtos principais.
    Use para obter contexto sobre concorrentes.
    """
    dados = {
        "TechNova AI": {
            "segmento": "Plataforma de automação com IA generativa",
            "fundacao": 2021,
            "funding": "Série B — US$ 45M (2024)",
            "funcionarios": "~180",
            "produtos": "AutoFlow (automação de workflows), NovaCopilot (assistente de código)",
            "clientes_alvo": "Empresas mid-market (200-2000 funcionários)",
            "diferencial": "Integração nativa com ERPs brasileiros (TOTVS, SAP B1)",
            "ultima_noticia": "Lançou integração com WhatsApp Business em jan/2025",
        },
        "DataPulse": {
            "segmento": "Analytics preditivo para e-commerce",
            "fundacao": 2019,
            "funding": "Série A — US$ 12M (2023)",
            "funcionarios": "~95",
            "produtos": "PulsePredict (previsão de demanda), PulsePrice (precificação dinâmica)",
            "clientes_alvo": "E-commerces com GMV > R$ 10M/mês",
            "diferencial": "Modelos treinados em dados de consumo brasileiro",
            "ultima_noticia": "Parceria com VTEX anunciada em fev/2025",
        },
        "AgentForge": {
            "segmento": "Framework para sistemas multi-agentes",
            "fundacao": 2023,
            "funding": "Seed — US$ 5M (2024)",
            "funcionarios": "~30",
            "produtos": "ForgeSDK (SDK para agentes), ForgeCloud (hosting de agentes)",
            "clientes_alvo": "Equipes de engenharia de IA em enterprises",
            "diferencial": "Deploy de agentes em edge computing",
            "ultima_noticia": "Open-source do ForgeSDK em dez/2024",
        },
    }

    if empresa in dados:
        info = dados[empresa]
        return (
            f"## {empresa}\n"
            f"- **Segmento:** {info['segmento']}\n"
            f"- **Fundação:** {info['fundacao']}\n"
            f"- **Funding:** {info['funding']}\n"
            f"- **Funcionários:** {info['funcionarios']}\n"
            f"- **Produtos:** {info['produtos']}\n"
            f"- **Clientes-alvo:** {info['clientes_alvo']}\n"
            f"- **Diferencial:** {info['diferencial']}\n"
            f"- **Última notícia:** {info['ultima_noticia']}\n"
        )
    else:
        return (
            f"Dados não encontrados para '{empresa}'. "
            f"Empresas disponíveis na base: {', '.join(dados.keys())}"
        )


# ============================================================
# TOOL 2: Gerar Relatório Markdown (BaseTool — herdada do LB1)
# ============================================================

class RelatorioInput(BaseModel):
    """Schema de entrada para a tool de relatório."""
    titulo: str = Field(..., description="Título do relatório")
    conteudo: str = Field(..., description="Conteúdo em Markdown do relatório")
    nome_arquivo: str = Field(
        default="relatorio",
        description="Nome do arquivo (sem extensão). Padrão: 'relatorio'"
    )


class GerarRelatorioTool(BaseTool):
    name: str = "Gerar Relatório Markdown"
    description: str = (
        "Gera um relatório em formato Markdown (.md) e salva em disco. "
        "Use para produzir entregáveis estruturados como análises, "
        "comparativos e sumários executivos."
    )
    args_schema: Type[BaseModel] = RelatorioInput

    def _run(self, titulo: str, conteudo: str, nome_arquivo: str = "relatorio") -> str:
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M")
        markdown = (
            f"# {titulo}\n\n"
            f"*Gerado automaticamente em {timestamp}*\n\n"
            f"---\n\n"
            f"{conteudo}\n"
        )

        filepath = f"outputs/{nome_arquivo}.md"
        with open(filepath, "w", encoding="utf-8") as f:
            f.write(markdown)

        return f"Relatório salvo em: {filepath} ({len(markdown)} caracteres)"


gerar_relatorio = GerarRelatorioTool()


# ============================================================
# TOOL 3: Buscar Notícias do Setor (@tool — NOVA no LB2)
# ============================================================
# Em produção: NewsAPI, Serper, Google News API.

@tool("Buscar Notícias do Setor")
def buscar_noticias(setor: str) -> str:
    """
    Busca as últimas notícias de um setor de mercado.
    Retorna 3-5 headlines com data e fonte.
    Use para contextualizar análises com informações recentes.
    """
    noticias = {
        "ia generativa": [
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
# TOOL 4: Score Competitivo (BaseTool — NOVA no LB2)
# ============================================================
# Demonstra BaseTool com Pydantic validation e lógica de scoring.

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
# TOOL 5: Consulta Base Interna via MCP (simulado — NOVA no LB2)
# ============================================================
# Demonstra o PATTERN de integração MCP.
# Em produção, usar MCPServerAdapter do crewai_tools:
#
# from crewai_tools import MCPServerAdapter
# mcp_tools = MCPServerAdapter(
#     server_params={
#         "url": "http://localhost:3001/sse",
#         "transport": "sse",
#     }
# )

@tool("Consultar Base Interna via MCP (simulado)")
def consultar_base_mcp(query: str) -> str:
    """
    Simula consulta a uma base de dados interna via MCP server.
    Em produção, isso seria uma conexão real a um MCP server
    que expõe dados do CRM, ERP ou data warehouse.
    """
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

    for key, resp in respostas.items():
        if key.replace("_", " ") in query.lower() or key in query.lower():
            return resp

    return (
        f"Query '{query}' não encontrada na base interna. "
        f"Dados disponíveis: {', '.join(respostas.keys())}"
    )
