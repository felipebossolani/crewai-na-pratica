"""
Tools customizadas para o projeto de Inteligência Competitiva.

Demonstra dois padrões:
1. @tool decorator — rápido, ideal para tools simples
2. BaseTool class — mais controle, ideal para tools complexas
"""

from crewai.tools import tool, BaseTool
from pydantic import BaseModel, Field
from typing import Type
from datetime import datetime


# ============================================================
# TOOL 1: Simulador de dados de mercado (via @tool decorator)
# ============================================================
# Em produção, isso seria uma API real (ex: Crunchbase, SimilarWeb).
# Aqui usamos dados simulados para a demo funcionar sem API key.

@tool("Pesquisar Dados de Mercado")
def pesquisar_dados_mercado(empresa: str) -> str:
    """
    Pesquisa dados públicos de mercado sobre uma empresa.
    Retorna informações como segmento, fundação, funding e produtos principais.
    Use para obter contexto sobre concorrentes.
    """
    # Dados simulados para demo — em produção, substituir por API real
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
# TOOL 2: Gerador de relatório MD (via BaseTool class)
# ============================================================
# Demonstra o padrão BaseTool — mais verboso, mas com validação
# de inputs via Pydantic e melhor documentação.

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


# Instância pronta para usar
gerar_relatorio = GerarRelatorioTool()
