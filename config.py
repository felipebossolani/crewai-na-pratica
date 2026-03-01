"""
Configuração de LLM para o curso CrewAI.

Padrão: OpenRouter com google/gemini-2.0-flash-exp:free (gratuito).
Troque para qualquer provider descomentando a seção desejada.
"""

import os
from dotenv import load_dotenv
from crewai import LLM

load_dotenv()

# ============================================================
# PROVIDER ATIVO: OpenRouter (gratuito)
# ============================================================
# Crie sua chave em https://openrouter.ai/keys
# O modelo gemini-2.0-flash-exp:free não cobra nada.

llm = LLM(
    model="openrouter/google/gemini-2.0-flash-exp:free",
    api_key=os.getenv("OPENROUTER_API_KEY"),
)

# ============================================================
# ALTERNATIVA 1: OpenAI
# ============================================================
# llm = LLM(
#     model="openai/gpt-4o-mini",
#     api_key=os.getenv("OPENAI_API_KEY"),
# )

# ============================================================
# ALTERNATIVA 2: Anthropic Claude
# ============================================================
# llm = LLM(
#     model="anthropic/claude-sonnet-4-20250514",
#     api_key=os.getenv("ANTHROPIC_API_KEY"),
# )

# ============================================================
# ALTERNATIVA 3: Groq (Llama 3 - rápido e gratuito)
# ============================================================
# llm = LLM(
#     model="groq/llama-3.3-70b-versatile",
#     api_key=os.getenv("GROQ_API_KEY"),
# )

# ============================================================
# ALTERNATIVA 4: Ollama (local, sem API key)
# ============================================================
# llm = LLM(
#     model="ollama/llama3.2",
#     base_url="http://localhost:11434",
# )

# ============================================================
# LLM para manager agent (hierarchical) — pode ser diferente
# ============================================================
manager_llm = llm  # Usa o mesmo por padrão; troque se quiser um modelo mais capaz
