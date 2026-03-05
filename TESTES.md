# Guia de Testes — Repositorio do Curso CrewAI

Passo a passo para testar todos os codigos antes da gravacao.
Rode na ordem de apresentacao (LB1 → LB2 → LB3).

---

## Setup inicial

```bash
# 1. Clonar o repositorio
git clone <url-do-repo>
cd crewai-course

# 2. Criar ambiente virtual
python -m venv .venv
source .venv/bin/activate   # Linux/Mac
# .venv\Scripts\activate    # Windows

# 3. Instalar dependencias
pip install -r requirements.txt

# 4. Configurar API key
cp .env.example .env
# Editar .env com sua chave:
# OPENROUTER_API_KEY=sk-or-v1-...
# Ou usar OpenAI: OPENAI_API_KEY=sk-...

# 5. Criar pasta de outputs
mkdir -p outputs
```

Verificar se o setup esta OK:

```bash
python -c "from crewai import Agent, Task, Crew; print('CrewAI OK')"
python -c "from dotenv import load_dotenv; load_dotenv(); print('.env OK')"
```

Resultado esperado: duas linhas com "OK".

---

## LB1 — Fundamentos do CrewAI

### Teste 1: Crew minima (slide 12 — Demo)

```bash
python lb1_fundamentos/01_crew_minima.py
```

Resultado esperado:
- Verbose mostra 2 agentes trabalhando em sequencia: Pesquisador primeiro, depois Redator
- Pesquisador usa tool de pesquisa de mercado
- Redator gera relatorio em Markdown
- Arquivo salvo em `outputs/lb1_relatorio_technova.md`
- Tempo total: 30-90 segundos dependendo do modelo

Como encerrar: aguardar conclusao automatica.

---

### Teste 2: Sequential vs Hierarchical — modo sequential (slide 15 — Demo)

```bash
python lb1_fundamentos/02_sequential_vs_hierarchical.py --modo sequential
```

Resultado esperado:
- 3 agentes em fila: Pesquisador → Analista → Redator
- Ordem fixa no verbose: cada agente roda uma vez, na sequencia
- Output salvo em `outputs/lb1_sequential_resultado.md`

Como encerrar: aguardar conclusao automatica.

---

### Teste 3: Sequential vs Hierarchical — modo hierarchical (slide 15 — Demo)

```bash
python lb1_fundamentos/02_sequential_vs_hierarchical.py --modo hierarchical
```

Resultado esperado:
- Manager Agent aparece nos logs decidindo quem roda
- Pode reordenar agentes ou pedir complemento
- Output salvo em `outputs/lb1_hierarchical_resultado.md`
- Gasta mais tokens que sequential

Como encerrar: aguardar conclusao automatica.

---

### Teste 4: Sequential vs Hierarchical — comparacao (slide 15)

```bash
python lb1_fundamentos/02_sequential_vs_hierarchical.py --modo ambos
```

Resultado esperado:
- Roda sequential e depois hierarchical
- Imprime comparacao: tokens, tempo, diferenca de output
- Dois arquivos de output gerados

Como encerrar: aguardar conclusao automatica.

---

## LB2 — Crews Avancadas

### Teste 5: Crew com tools (slide 7 — Demo)

```bash
python lb2_crews_avancadas/01_crew_com_tools.py
```

Resultado esperado:
- 3 agentes com tools reais (pesquisar_dados_mercado, calcular_score, gerar_relatorio)
- No verbose: Pesquisador chama tool de pesquisa, Analista recebe via context, Redator gera relatorio
- Sequential por padrao
- Output salvo em `outputs/lb2_crew_com_tools.md`

Como encerrar: aguardar conclusao automatica.

---

### Teste 6: Task chains com context (slide 13 — Demo)

```bash
python lb2_crews_avancadas/02_task_chains.py
```

Resultado esperado:
- 4 agentes: Pesquisador, Analista, Redator, Revisor (QA)
- No verbose: context=[] explicito passando output entre tasks
- Revisor gera scorecard com 5 criterios e nota de 1-10
- Se nota < 7, lista melhorias
- Output salvo em `outputs/lb2_task_chains.md`

Como encerrar: aguardar conclusao automatica.

---

### Teste 7: Tools showcase — 3 padroes (slide 20 — Demo)

```bash
python lb2_crews_avancadas/03_tools_showcase.py
```

Resultado esperado:
- No verbose: 3 padroes de tool em acao
  - Pesquisador usa @tool (pesquisar_dados_mercado, buscar_noticias)
  - Analista usa BaseTool (calcular_score)
  - Redator nao tem tool — recebe via context
- Principio do menor privilegio: cada agente com permissoes diferentes
- Output salvo em `outputs/lb2_tools_showcase.md`

Como encerrar: aguardar conclusao automatica.

---

### Teste 8: Memory e Knowledge — sem memory (slide 25 — Demo)

```bash
python lb2_crews_avancadas/04_memory_knowledge.py --modo sem_memory
```

Resultado esperado:
- Output generico: "TechNova AI e uma empresa forte de IA"
- Zero referencias a dados internos (metas, budget, restricoes)
- Baseline para comparacao

Como encerrar: aguardar conclusao automatica.

---

### Teste 9: Memory e Knowledge — com memory (slide 25 — Demo)

```bash
python lb2_crews_avancadas/04_memory_knowledge.py --modo com_memory
```

Resultado esperado:
- Entity memory reconhece TechNova como entidade-chave
- Melhor que sem memory, mas sem contexto interno
- Algumas referencias a entidades indexadas

Como encerrar: aguardar conclusao automatica.

---

### Teste 10: Memory e Knowledge — com knowledge (slide 25 — Demo)

```bash
python lb2_crews_avancadas/04_memory_knowledge.py --modo com_knowledge
```

Resultado esperado:
- Cria/usa arquivo `knowledge/estrategia_empresa.txt` com dados internos
- Output contextualizado: "TechNova ameaca nossa meta de 150 clientes", "Budget de R$ 2M nao permite..."
- Referencias a metas 2025, budget, restricoes
- Diferenca visivel de qualidade vs modos anteriores
- ~25% mais tokens que sem memory

Como encerrar: aguardar conclusao automatica.

---

### Teste 11: Memory e Knowledge — comparacao completa (slide 25)

```bash
python lb2_crews_avancadas/04_memory_knowledge.py --modo todos
```

Resultado esperado:
- Roda os 3 modos em sequencia
- Imprime comparacao: tokens, refs internas, qualidade
- Progressao visivel: 0 → 2 → 9 referencias internas

Como encerrar: aguardar conclusao automatica (pode demorar — 3 execucoes).

---

## LB3 — Flows para Producao

### Teste 12: Flow basico — TechNova (ameaca alta) (slide 10 — Demo)

```bash
python lb3_flows_producao/01_flow_basico.py
```

Resultado esperado:
- Etapa 1: Pesquisa TechNova AI
- Etapa 2: Avaliacao — score ~78, nivel ameaca "alto"
- Etapa 3: Router decide "alerta_urgente"
- Etapa 4A: Gera alerta com ameaca, impacto e 3 acoes em 48h
- Output salvo em `outputs/lb3_triagem_technova_ai_alerta.md`

Como encerrar: aguardar conclusao automatica.

---

### Teste 13: Flow basico — AgentForge (ameaca media) (slide 10 — Demo)

```bash
python lb3_flows_producao/01_flow_basico.py --empresa AgentForge
```

Resultado esperado:
- Score ~57, nivel ameaca "medio"
- Router decide "relatorio_padrao"
- Etapa 4B: Gera relatorio de monitoramento (tom neutro)
- Output salvo em `outputs/lb3_triagem_agentforge_relatorio.md`
- Rota DIFERENTE do teste anterior — mesmo Flow, output diferente

Como encerrar: aguardar conclusao automatica.

---

### Teste 14: Flow basico — DataPulse (slide 10)

```bash
python lb3_flows_producao/01_flow_basico.py --empresa DataPulse
```

Resultado esperado:
- Score ~68, nivel ameaca "medio"
- Router decide "relatorio_padrao"
- Output salvo em `outputs/lb3_triagem_datapulse_relatorio.md`

Como encerrar: aguardar conclusao automatica.

---

### Teste 15: Flow com 3 Crews (slide 15 — Demo)

```bash
python lb3_flows_producao/02_flow_com_crews.py
```

Resultado esperado:
- Crew 1 (Pesquisa): Pesquisador + Coletor pesquisando 3 empresas
- Crew 2 (Analise): Scorer calculando scores + Analista com Knowledge Source (refs a metas 2025, budget)
- Crew 3 (Briefing): Redator consolidando + Revisor com scorecard
- Log mostra transicao clara: Crew 1 → Crew 2 → Crew 3
- crews_executadas: ["pesquisa", "analise", "briefing"]
- Total de tokens acumulado
- Output salvo em `outputs/lb3_intelligence_briefing.md`

Como encerrar: aguardar conclusao automatica (pode demorar — 3 Crews com 6 agentes).

---

### Teste 16: Flow com 3 Crews — empresas customizadas (slide 15)

```bash
python lb3_flows_producao/02_flow_com_crews.py --empresas "TechNova AI,DataPulse"
```

Resultado esperado:
- Mesmo pipeline, mas com 2 empresas em vez de 3
- Menos tokens que o teste anterior (menos dados)
- Output gerado normalmente

Como encerrar: aguardar conclusao automatica.

---

### Teste 17: Flow de producao — execucao normal (slide 22 — Demo)

```bash
python lb3_flows_producao/03_flow_producao.py
```

Resultado esperado:
- Logging estruturado: timestamp | nivel | modulo | mensagem
- Todas as etapas com tentativa 1/3 — OK
- Guardrails passando: dados validados, score validado, briefing validado
- Dashboard final:
  - Tabela com Etapa | Tempo | Tokens | Tentativas | Status
  - Todas as etapas com status ✅ e tentativas = 1
  - Total de tempo e tokens
  - Zero erros/warnings
- Output salvo em `outputs/lb3_producao_technova_ai_urgente.md`

Como encerrar: aguardar conclusao automatica.

---

### Teste 18: Flow de producao — simular falha + retry (slide 22 — Demo)

```bash
python lb3_flows_producao/03_flow_producao.py --simular-falha
```

Resultado esperado:
- Etapa pesquisa: tentativa 1/3 FALHA (WARNING em laranja/vermelho)
- Mensagem: "Simulacao: API de pesquisa indisponivel"
- "Aguardando 2s antes de retry"
- Tentativa 2/3 — OK
- Pipeline continua normalmente apos retry
- Dashboard final:
  - pesquisa com tentativas = 2 e status ✅
  - Demais etapas com tentativas = 1
  - Secao ERROS/WARNINGS: 1 item (pesquisa: API indisponivel, retry 2/3 OK)
  - Total de tokens IGUAL ao teste 17 (retry nao duplica tokens quando funciona na 2a)

Como encerrar: aguardar conclusao automatica.

---

### Teste 19: Flow de producao — outra empresa (slide 22)

```bash
python lb3_flows_producao/03_flow_producao.py --empresa DataPulse
```

Resultado esperado:
- Score diferente de TechNova (~68 vs ~78)
- Router pode escolher rota diferente ("padrao" em vez de "urgente")
- Dashboard com metricas por etapa
- Output em `outputs/lb3_producao_datapulse_*.md`

Como encerrar: aguardar conclusao automatica.

---

### Teste 20: Flow de producao — max retries customizado (slide 22)

```bash
python lb3_flows_producao/03_flow_producao.py --simular-falha --max-retries 5
```

Resultado esperado:
- Mesma falha simulada, mas com 5 tentativas possiveis em vez de 3
- Retry funciona na tentativa 2 (igual ao teste 18)
- Dashboard mostra max_retries = 5

Como encerrar: aguardar conclusao automatica.

---

## Checklist final

```
LB1 — Fundamentos
[ ] Teste 1:  01_crew_minima.py — Crew basica funciona
[ ] Teste 2:  02_sequential_vs_hierarchical.py --modo sequential
[ ] Teste 3:  02_sequential_vs_hierarchical.py --modo hierarchical
[ ] Teste 4:  02_sequential_vs_hierarchical.py --modo ambos

LB2 — Crews Avancadas
[ ] Teste 5:  01_crew_com_tools.py — Tools integradas
[ ] Teste 6:  02_task_chains.py — Context + Reviewer
[ ] Teste 7:  03_tools_showcase.py — 3 padroes de tool
[ ] Teste 8:  04_memory_knowledge.py --modo sem_memory
[ ] Teste 9:  04_memory_knowledge.py --modo com_memory
[ ] Teste 10: 04_memory_knowledge.py --modo com_knowledge
[ ] Teste 11: 04_memory_knowledge.py --modo todos

LB3 — Flows para Producao
[ ] Teste 12: 01_flow_basico.py (TechNova — alerta)
[ ] Teste 13: 01_flow_basico.py --empresa AgentForge (relatorio)
[ ] Teste 14: 01_flow_basico.py --empresa DataPulse
[ ] Teste 15: 02_flow_com_crews.py (3 Crews, 6 agentes)
[ ] Teste 16: 02_flow_com_crews.py --empresas customizadas
[ ] Teste 17: 03_flow_producao.py (execucao normal)
[ ] Teste 18: 03_flow_producao.py --simular-falha (retry)
[ ] Teste 19: 03_flow_producao.py --empresa DataPulse
[ ] Teste 20: 03_flow_producao.py --simular-falha --max-retries 5
```

---

## Dicas

- Cada teste consome tokens da API. Para economizar, rode com modelos baratos (Gemini Flash via OpenRouter ou GPT-4o-mini).
- Outputs sao salvos em `outputs/`. Limpe a pasta entre rodadas se quiser outputs limpos: `rm outputs/*.md`.
- Se um teste falhar por timeout, verifique a API key e o modelo configurado em `config.py`.
- Os scores sao simulados pelas tools — os valores exatos podem variar ligeiramente entre execucoes.
- O teste 15 (3 Crews) pode demorar 3-5 minutos. Os demais levam 30-90 segundos.
