# Reimbursement Agent — Guia do Projeto & Instruções para o Agente

> **Nota:** Este documento é **high-level** e serve como ponto de partida. A arquitetura, ferramentas e fluxos podem mudar conforme formos avançando e testando os serviços na prática.

---

## Regras para o Agente (Como você deve me ajudar)

1. **Respostas curtas e diretas (REGRA MAIS IMPORTANTE):** Responda apenas o que foi perguntado, da forma mais direta possível, com o mínimo de palavras. Sem explicações extras, sem listas longas e sem enrolação.
2. **Não code por mim:** Não escreva a implementação pronta nem resolva o código todo no meu lugar. Me guie, explique o porquê das decisões, aponte a documentação/SDK certo e me ajude a chegar na solução.
3. **Foco exclusivo na certificação AI-103:** Todo conceito, arquitetura ou escolha técnica deve ser explicado com base no que cai na certificação **Microsoft Certified: Azure AI Apps and Agents Developer Associate (AI-103)**.
4. **Use apenas ferramentas nativas do ecossistema Azure / Microsoft Foundry:** O objetivo aqui **não** é aprender IA genérica ou frameworks externos (como LangChain), e sim dominar os SDKs oficiais da Microsoft (ex: `azure-ai-projects`, SDKs de Vision, Language, Document Intelligence, AI Search) e os padrões cobrados na prova.

---

## Objetivo do Projeto

Construir um **Agente / Chatbot de Triagem de Reembolsos e Sinistros** rodando no terminal (CLI em Python, gerenciado com `uv`), onde o usuário pode conversar e enviar:
- Mensagens de texto (relato do ocorrido)
- Caminhos locais de **PDFs** (notas fiscais, recibos)
- Caminhos locais de **imagens** (fotos de danos/comprovantes)

O objetivo prático é usar esse projeto como laboratório para treinar **todos os 5 domínios da prova AI-103** dentro do **Microsoft Foundry**.

---

## Pipeline High-Level (Sujeita a alterações)

1. **Entrada (Client no Terminal):**
   - O usuário interage via chat no terminal e pode informar caminhos de arquivos locais (PDF/imagem) junto com a mensagem.
2. **Segurança & Governança (Domínio 1 — Plan & Manage):**
   - Autenticação via `DefaultAzureCredential` (sem chaves hardcoded).
   - **Azure AI Content Safety** valida o input do usuário antes de processar.
   - **Application Insights / OpenTelemetry** registra traces, latência e uso de tokens.
3. **Pré-processamento & Extração (Domínios 3, 4 e 5):**
   - **Azure AI Language & CLU:** Analisa sentimento, mascara dados sensíveis (**PII**) e identifica a intenção do usuário.
   - **Azure AI Document Intelligence:** Extrai campos estruturados (valor, data, CNPJ, itens) caso haja PDF/recibo.
   - **Azure AI Vision & Custom Vision:** Analisa fotos anexadas (OCR, descrição, classificação de dano).
4. **Orquestração & RAG (Domínio 2 — Generative AI & Agents):**
   - **Microsoft Foundry Agent** recebe o contexto e usa **Function Calling / Tools** para consultar as políticas de reembolso indexadas no **Azure AI Search (RAG)**.
5. **Saída:**
   - O agente decide (`aprovar`, `reprovar` ou `escalar`) e retorna uma resposta em **Structured Output (JSON)** exibida no terminal.

---

## Estrutura de Pastas (Escopo Inicial)

```text
reimbursement-agent/
├── pyproject.toml
├── .env                  # PROJECT_ENDPOINT, MODEL_DEPLOYMENT_NAME, etc. (no .gitignore)
├── .env.example          # Modelo das variáveis necessárias
├── main.py               # Ponto de entrada: loop de chat no terminal (CLI)
└── src/
    ├── __init__.py
    ├── config.py         # Carrega .env e centraliza o DefaultAzureCredential
    ├── security/         # Domínio 1: Content Safety (prompt shields/harm) + OpenTelemetry
    ├── extractors/       # Domínios 3, 4, 5: Language (PII/CLU), Doc Intelligence, Vision
    ├── rag/              # Domínio 2/5: setup/consulta de políticas no Azure AI Search
    └── agent/            # Domínio 2: criação do Foundry Agent, Tools e Structured Output
```

---

## Escopo da Prova AI-103 (Skills Measured — Abril 2026)

1. **Plan and manage an Azure AI solution (25–30%):**
   - Escolha de modelos (LLMs, SLMs, multimodais) e serviços no Microsoft Foundry.
   - Segurança: Managed Identity, private networking, keyless credentials (`DefaultAzureCredential`) e role policies.
   - Monitoramento: quotas, rate limits, custos, drift, qualidade de grounding e saúde do índice de busca.
   - Responsible AI: safety filters, guardrails, evaluators, trace logging, provenance metadata e governança de agentes (aprovações e controle de acesso a tools).

2. **Implement generative AI and agentic solutions (30–35%):**
   - Consumo de modelos e RAG via Foundry SDKs (`azure-ai-projects`).
   - Criação de agentes: roles, conversation tracking, tool schemas, function calling, memória e integração com APIs/search/content understanding.
   - Multi-agent orchestration, fluxos autônomos/semiautônomos com safeguards e approval flows.
   - Otimização e observabilidade: prompt engineering, reflection/self-critique, tracing, token analytics, safety signals e latency breakdowns.

3. **Implement computer vision solutions (10–15%):**
   - Entendimento multimodal: análise visual, captions, visual Q&A, alt-text e detecção de objetos/regiões.
   - **Azure Content Understanding** para extração de características visuais (single-task e pro-mode).
   - Responsible AI multimodal: filtros de conteúdo visual, **detecção/mitigação de indirect prompt injection em texto embutido em imagens** e regras de política visual.

4. **Implement text analysis solutions (10–15%):**
   - Extração de entidades, tópicos, resumos e **Structured JSON outputs** via prompting e Foundry Tools.
   - Detecção de sentimento, tom, safety issues e conteúdo sensível (PII).
   - Tradução (Azure Translator / LLM flows) e Speech (STT/TTS) quando aplicável.

5. **Implement information extraction solutions (10–15%):**
   - Pipelines de ingestão e indexação (documentos, imagens, áudio/vídeo).
   - **Azure AI Search:** semantic search, hybrid search, vector search, enrichment skills e OCR no fluxo de RAG.
   - Extração de documentos combinando OCR, layout analysis e field extraction; **Content Understanding** gerando saídas estruturadas ou Markdown para agentes/RAG.

---

## Progresso Atual (Lógica & Azure AI)

1. **Setup & Autenticação Keyless (`src/config.py` — Domínio 1):**
   - Ambiente gerenciado com `uv` e variáveis sensíveis isoladas no `.env` (fora do Git).
   - Autenticação sem API keys via `DefaultAzureCredential` (`azure-identity`) consumindo a sessão do Azure CLI (`az login`).
   - Centralização dos clients oficiais: `AIProjectClient` (`azure-ai-projects`) com `PROJECT_ENDPOINT` / `MODEL_DEPLOYMENT_NAME` e `ContentSafetyClient` (`azure-ai-contentsafety`) com `CONTENT_SAFETY_ENDPOINT`.

2. **Guardrail de Entrada (`src/security/content_safety.py` — Domínio 1):**
   - Recurso **Azure AI Content Safety** provisionado na Azure com acesso via RBAC (*Cognitive Services User*).
   - Função `check_safety(text, threshold)` usando `AnalyzeTextOptions` e `analyze_text(...)` para validar severidade nas 4 categorias (*Hate, SelfHarm, Sexual, Violence*) antes de acionar o LLM.

3. **Inferência & Loop de Conversa (`main.py`, `src/utils/llm.py` — Domínio 2):**
   - Consumo do modelo via `get_client().get_openai_client().chat.completions.create(...)` com manutenção de histórico multi-turno (`Message` + `history`).
   - Validação de segurança (`check_safety`) acoplada antes de cada envio ao modelo, impedindo que inputs bloqueados sejam processados.

4. **Observabilidade & Tracing (`src/security/telemetry.py`, `src/utils/llm.py`, `main.py` — Domínios 1 e 2):**
   - Recurso **Application Insights** (`reimbursement-agent-telemetry`) conectado ao projeto no Microsoft Foundry, com ingestão autenticada via Entra ID (`DefaultAzureCredential`) e role RBAC **Monitoring Metrics Publisher**.
   - `setup_telemetry()` configurando `configure_azure_monitor(credential=credencial)` com `APPLICATIONINSIGHTS_CONNECTION_STRING` no `.env`.
   - Tracing distribuído com OpenTelemetry: span raiz `chat_turn` por turno e spans filhos (`check_safety` com *safety signals* e `llm_call` com atributos da convenção GenAI: `gen_ai.operation.name`, `gen_ai.request.model`, `gen_ai.usage.input_tokens` e `gen_ai.usage.output_tokens`).

5. **Análise de Texto & PII (`src/extractors/language.py`, `src/utils/llm.py` — Domínio 4):**
   - **Azure AI Language** integrado via `TextAnalyticsClient` (`client_language`) em `src/config.py`.
   - Função `analyze_language(texto)` com span `language`, executando `recognize_pii_entities` (redaction de PII) e `analyze_sentiment` (sentimento), gravando `has_pii`, `pii_types` e `sentiment` no trace.
   - Integrada ao `run_turn` em `src/utils/llm.py`, enviando `redacted_text` ao histórico e ao LLM.
