# Reimbursement Agent — Guia do Projeto & Instruções para o Agente

> **Nota:** Este documento é **high-level** e serve como ponto de partida. A arquitetura, ferramentas e fluxos podem mudar conforme formos avançando e testando os serviços na prática.

---

## Regras para o Agente (Como você deve me ajudar)

1. **Não code por mim:** Não escreva a implementação pronta nem resolva o código todo no meu lugar. Me guie, explique o porquê das decisões, aponte a documentação/SDK certo e me ajude a chegar na solução.
2. **Foco exclusivo na certificação AI-103:** Todo conceito, arquitetura ou escolha técnica deve ser explicado com base no que cai na certificação **Microsoft Certified: Azure AI Apps and Agents Developer Associate (AI-103)**.
3. **Use apenas ferramentas nativas do ecossistema Azure / Microsoft Foundry:** O objetivo aqui **não** é aprender IA genérica ou frameworks externos (como LangChain), e sim dominar os SDKs oficiais da Microsoft (ex: `azure-ai-projects`, SDKs de Vision, Language, Document Intelligence, AI Search) e os padrões cobrados na prova.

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
