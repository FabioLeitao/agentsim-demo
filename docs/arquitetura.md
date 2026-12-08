# Arquitetura — agentsim-demo

Base da arquitetura da vitrine de Segurança de IA (tarefa M3.1). Todo desenho (`docs/desenho/<ID>.md`) e todo código seguem este documento. As decisões estão em `docs/decisoes.md` (ADR-NNN); a arquitetura do produto original continua descrita em `KnowledgeBase/ARCHITECTURE.md`, que vale para o que este documento não muda.

## 1. Visão

```
Navegador (static/: index.html, app.js, style.css)
   │  HTTP JSON + SSE (/api/jobs/<id>/events)
   ▼
server.py  ── site_access.py (login opcional)
   │  job em thread de fundo; emit(kind, data) → execution_log.enrich → job["events"] → SQLite executions
   ▼
runtime.py / orchestration.py  (CrewAI: Agent, Task, Crew)
   │                     │
   │                     └─ runtime.ResponsesLLM.call ──► provedor (OpenAI Responses ou compatível)
   │                              ▲ guardrails de entrada e saída, escopo dos pedidos de ferramenta
   ▼
ferramentas: harness.py, brain.py, external_mcp.py, mcp_documents.py, native_images.py, artifact_history.py
   ▲ cada ferramenta passa por security.tool_policy.guard_tools (escopo + gate HITL)
   │
security/  (novo)  ── hitl_gate.py ──► hitl-review-graph (LangGraph) ──► .local/hitl.sqlite (checkpoints)
                   ── guardrails.py ──► langchain-core (Runnables determinísticos)
                   ── hitl_decisions.py ◄── server.py (POST da decisão humana)
SQLite (.local/agentsim.db: estado, runs, executions, conversas) · arquivos protegidos em .local/
```

- **Uma execução real por vez** (ADR-001), em thread de fundo. O navegador acompanha pelo SSE, que manda o job inteiro a cada mudança de status ou de número de eventos.
- **Demonstração local** (R10): `python server.py` ou `docker compose` em loopback. A implantação protegida do original (ADR-005) continua no código, sem uso neste fork.

## 2. Camadas e dependências

| Camada | Módulos | Pode importar |
|---|---|---|
| Entrada HTTP | `server.py`, `site_access.py` | todas as de baixo |
| Execução | `runtime.py`, `orchestration.py`, `execution_context.py`, `execution_log.py`, `ebook_workflow.py`, `starter_crew.py` | ferramentas, segurança, dados |
| Ferramentas e artefatos | `harness.py`, `brain.py`, `quote_pdf.py`, `magazine_pdf.py`, `editorial_html.py`, `native_images.py`, `external_mcp.py`, `mcp_documents.py`, `artifact_history.py`, `plugin_import.py`, `skill_files.py`, `skill_runtime.py`, `customer_base.py` (M3.3) | dados |
| Segurança (novo) | `security/` | só a biblioteca padrão, `langgraph`/`review_graph` (só em `hitl_gate.py`), `langchain*` (só em `guardrails.py`) |
| Dados e configuração | `auth.py`, `profiles.py`, `conversation_store.py`, `pricing_demo.py`, `synthetic_insurer.py` (M3.2, só biblioteca padrão) | nada das camadas de cima |

Regras:
- **Uma camada nunca importa a de cima.** O código herdado tem importações tardias que já cruzam camadas (por exemplo, `brain.py` importa `harness`); elas ficam como estão, mas código novo não cria importação nova para cima.
- **`security/` é uma folha:** não importa `server`, `runtime`, `orchestration`, `brain`, `harness` nem as ferramentas. Recebe `emit`, o relógio e os dados por parâmetro (ADR-014).
- **A decisão humana só entra por HTTP:** só `server.py` importa `security.hitl_decisions`. Nenhuma ferramenta, agente ou módulo de execução importa esse módulo, e nenhuma ferramenta recebe uma referência a ele.
- **Dois pontos de interceptação, uma chamada cada** (o resto do código não é tocado):
  1. **Ferramentas:** `security.tool_policy.guard_tools(actor, tools, ctx) -> list[BaseTool]` envolve a lista final de ferramentas nos dois lugares onde ela é montada: `runtime.build_agent` (antes de criar o `Agent`) e `orchestration.ObservedAgent.get_delegation_tools` (gerente). O envoltório confere o escopo (R17) e, se a ferramenta for sensível, passa pelo gate HITL (R15).
  2. **Modelo:** `runtime.ResponsesLLM.call` chama os guardrails de entrada (mensagens que vão ao provedor, inclusive resultados de ferramentas) e de saída (texto devolvido), e confere se cada chamada de função pedida pelo modelo está no escopo do agente.
  - A **mensagem do usuário** é conferida uma vez no início do job (`server.Handler` → função de trabalho), antes de `runtime.execute`, para o bloqueio aparecer no Watch & run mesmo sem nenhum agente rodar.
- **Os `guardrail=` de tarefa do CrewAI** (`pdf_result_guardrail`, `image_result_guardrail`) validam o resultado da tarefa; não são guardrails de segurança e continuam onde estão. Eles precisam aceitar uma ação negada pelo humano como resultado válido (seção 3.3).
- **Pastas:** código de aplicação na raiz (como no original), `security/` como pacote, `static/` para o frontend, `tests/` para os testes do dev, `tests/aceitacao/` para os do QA, `scripts/` para scripts de operação, `docs/` para gestão e desenho, `KnowledgeBase/` para a documentação herdada (não editar, exceto o `STATUS.md` quando a M3.4 pedir).

**Como se garante:** `tests/test_camadas.py` (F0.6, ADR-026), um teste da suíte que lê os `import` com `ast` e confere os contratos abaixo, transitivos pelos módulos próprios onde indicado. O `import-linter` foi descartado: a sondagem de 2026-12-08 (`import-linter` 2.17) recusou os módulos soltos da raiz em `root_packages` (`'server' is a module, not a package`), e os contratos que partem desses módulos precisariam do teste com `ast` de qualquer jeito.
- C1: `security` não importa `server`, `runtime`, `orchestration`, `brain`, `harness`, `external_mcp`, `native_images`, `artifact_history` (transitivo);
- C2: `runtime`, `orchestration`, `brain`, `harness`, `external_mcp`, `native_images`, `artifact_history`, `execution_context` e o resto de `security` não importam `security.hitl_decisions` (transitivo);
- C3 e C4: nenhum módulo fora de `security.hitl_gate` importa `langgraph` ou `review_graph`, e nenhum fora de `security.guardrails` importa `langchain` ou `langchain_core` (direto);
- C5: nenhuma importação dinâmica em `security/`.

## 3. LangChain, LangGraph e CrewAI juntos

### 3.1 Papel de cada um

| Biblioteca | Papel | Onde |
|---|---|---|
| CrewAI | continua dono dos agentes, tarefas, times, delegação e ferramentas (ADR-002) | `runtime.py`, `orchestration.py` |
| LangGraph (pelo `hitl-review-graph`) | só o motor do gate HITL: `interrupt()` antes da ação sensível e checkpoint em SQLite | `security/hitl_gate.py` |
| LangChain (`langchain-core`) | só a cadeia de guardrails (`Runnable`s determinísticos) | `security/guardrails.py` |

Nenhum agente vira agente LangChain e nenhum fluxo de agentes vira grafo LangGraph. O LangGraph orquestra só a decisão humana; o CrewAI orquestra o trabalho.

### 3.2 Convivência no mesmo ambiente Python (sondagem de 2026-12-08)

Sondagem num contêiner `python:3.12-slim-bookworm`, com o código montado só leitura e `uv pip compile --universal` (o mesmo modo do `requirements.lock`):

1. **Com o `crewai==1.15.28` atual não dá:** o `hitl-review-graph` v0.1.0 (commit `a7b57771d2a23c68588b25c9e20ebc6c60f60aa8`) exige `mcp>=1.30`, e o `crewai==1.15.28` fixa `mcp~=1.28.1`. O resolvedor não acha solução.
2. **Com o `crewai==1.15.50`** (mesma série 1.15, aceita `mcp>=1.30,<2`), a resolução fecha: `crewai 1.15.50`, `mcp 1.30.0`, `langgraph 1.2.25`, `langgraph-checkpoint-sqlite 3.1.3`, `langchain-core 1.9.2`, `openai 2.54.0`, `pydantic 2.12.5`. A sondagem incluiu também `langchain>=1,<2` (que a base depois exclui, item 5); as versões e as 162 linhas que mudaram no lock são desse conjunto, e o lock final, sem o `langchain`, muda um pouco menos.
3. **A suíte atual com o `crewai==1.15.50`:** 77 de 78 passaram, o mesmo resultado do `crewai==1.15.28` na mesma sondagem. A única falha (`test_site_access.py::...::test_remote_native_login_uses_device_flow_and_returns_code`) é da sondagem, não da versão: o teste grava em `<repositório>/.local/image-runtime`, e o código estava montado só leitura (`OSError: [Errno 30] Read-only file system: '/src/.local'`). A F0.2 corrige o isolamento desse teste.
4. **O gate funciona no mesmo processo do CrewAI:** `create_review_graph(checkpointer=SqliteSaver(...))` sem provedor de modelo para no `human_gate` (`next: ('human_gate',)`) e retoma com `Command(resume="approve")` ou `Command(resume="reject")` a partir de **outra instância** do grafo sobre o mesmo SQLite (o caso real: o pedido nasce na thread do job e a decisão chega pela thread do HTTP). O LangGraph avisa que desserializar `review_graph.state.Diff` do checkpoint "será bloqueado numa versão futura": o adaptador registra o tipo em `allowed_msgpack_modules` (primeiro teste da M4.1), e o `langgraph` fica fixado no lock.
5. **A primitiva LangChain roda fora de um agente LangChain:** `langchain_core.runnables.RunnableLambda` funciona chamada do código do CrewAI, sem modelo e de forma determinística. O `PIIMiddleware` da `langchain` 1.x existe, mas é middleware de agente (`before_model`/`after_model` do `create_agent`) e os detectores dele ficam num módulo privado (`langchain.agents.middleware._redaction`); não dependemos deles. O pacote `langchain` não entra nas dependências; só o `langchain-core`, que já vem com o `hitl-review-graph`.

**Decisão (ADR-013), aprovada pelo operador em 2026-12-08:** atualizar o `crewai` de 1.15.28 para 1.15.50 (mesma série, tarefa F0.8) e depois fixar o `hitl-review-graph` no `requirements.txt` e no lock (M4.1). LangGraph, LangChain e CrewAI rodam no mesmo processo. A alternativa, um serviço separado só com o `hitl-review-graph` falando HTTP com o AgentSim, fica registrada e descartada: dobra o compose, os testes e as falhas possíveis para resolver um conflito que a atualização resolve. Risco: a suíte roda com LLM roteirizado; o `crewai` 1.15.50 com um provedor real ainda não foi exercitado, e isso entra no roteiro da L1.2.

**Fixação do `hitl-review-graph`:** por URL do arquivo do commit, sem `git` na imagem: `hitl-review-graph @ https://github.com/FabioLeitao/hitl-review-graph/archive/a7b57771d2a23c68588b25c9e20ebc6c60f60aa8.tar.gz` no `requirements.txt`, e o lock regenerado com `uv pip compile requirements.txt --python-version 3.12 --universal -o requirements.lock`. Quando a hitl-review-graph#19 sair numa versão nova, a troca é um commit que muda só essa linha e o lock (P7).

### 3.3 Mecânica do gate HITL (R15, R16)

```
agente chama ferramenta sensível
  └─ envoltório (tool_policy) → HitlGate.request(acao, args, ctx)
       ├─ monta o diff sintético +++ b/acao/<acao>.json
       ├─ graph.invoke(ReviewState(...), thread_id="<runId>:<gateId>")  → para no interrupt
       ├─ emit("hitl_requested", …)                → Watch & run e chat mostram a ação pendente
       └─ espera (threading.Event) até a decisão ou o prazo
humano → POST /api/jobs/<jobId>/gates/<gateId>  (server.py → security.hitl_decisions.decide)
       ├─ graph.invoke(Command(resume="approve"|"reject"), mesmo thread_id)
       ├─ emit("hitl_decided", …)
       └─ acorda a espera
envoltório: aprovado → roda a ferramenta original; rejeitado ou expirado → devolve ao agente o texto da negativa
```

Regras:
- **Ações sensíveis** ficam num registro declarativo, `security/policy.py` (`SENSITIVE_ACTIONS`: nome da ferramenta → rótulo em pt-BR). Hoje: `publish_quote` → "Emitir cotação" (P9). A consulta à base de clientes é a ferramenta `query_customers(query: str)` (M3.3, `customer_base.py`) → "Consultar a base de clientes"; o payload dela é `{"arguments": {"query": …}, "context": {}}`.
- **O que o humano vê e assina (o payload da ação):** as ferramentas sensíveis podem não ter argumentos (`publish_quote()` lê a cotação de `config["quoteProgress"]`). Por isso o payload é `{"arguments": <kwargs da chamada>, "context": <dados da ação>}`, e os dados da ação vêm de um **provedor de payload** que a camada de execução passa no `ctx` de `guard_tools` (`ctx.action_payload(acao, kwargs) -> dict`), porque `security/` não importa `brain` nem `runtime`. Para `publish_quote`, o provedor (em `runtime`/`brain`) devolve o veículo, o parceiro, o total, a moeda, a fórmula e a revisão do Brain; para a consulta à base de clientes, o filtro pedido. O evento `hitl_requested` mostra esse payload com máscara, e o `argsDigest` é calculado sobre ele sem máscara.
- **Pré-condição:** se a ação ainda não pode acontecer (ex.: nenhuma cotação calculada), o provedor levanta `ActionUnavailable("<motivo>")`; o envoltório devolve o motivo ao agente **sem abrir gate e sem chamar a ferramenta**.
- **Nada roda antes da decisão, e roda o que foi aprovado:** a ferramenta original só é chamada depois de `approved`, e só se o payload recalculado na hora de executar tiver o mesmo `argsDigest` aprovado; se mudou, a ação é negada (`reason`: "Os dados da ação mudaram depois da aprovação").
- **Rejeição não derruba a execução:** o envoltório devolve ao agente "Ação negada pelo revisor humano: <motivo>. Não tente de novo; informe o usuário." O job termina `completed`. Os validadores de resultado (`pdf_result_guardrail`) aceitam como válido um resultado cuja ação foi negada no mesmo job.
- **Idempotência:** no mesmo job, a mesma ação com o mesmo `argsDigest` já rejeitada ou expirada devolve a mesma negativa, sem abrir outro gate.
- **Prazo:** suposição adotada, 300 s; ao expirar, a ação é negada com o motivo "prazo esgotado" (decisão `expired`). O prazo é configurável por `AGENTSIM_HITL_TIMEOUT_SECONDS`. Pergunta em aberto ao cliente (seção 14).
- **Espera e orçamento do agente:** premissa a confirmar na M4.2: o `max_execution_time` do CrewAI conta o tempo de espera humana. Se contar, o agente com ferramenta sensível ganha orçamento extra igual ao prazo do gate, registrado como o `workflow_budget` já faz.
- **A pausa não muda o status do job:** ele continua `running`; o laço do SSE não muda, porque o evento novo já muda a assinatura `(status, len(events))`.
- **Falha fechada:** exceção no adaptador, no grafo ou no checkpoint = ação negada, com `hitl_decided` `decision: "rejected"`, `decidedBy: "sistema"` e o motivo.
- **Reinício:** um gate pendente quando o servidor cai morre com o job (`recover_jobs` já marca `interrupted`). Nada é retomado (P2, fora do MVP).
- **Quem decide:** o `username` da sessão de `site_access` quando há `AGENTSIM_LOGIN_FILE`; sem login (o caso da demo local), `operador-local` (ADR-016). Como isso aparece na tela, é pergunta ao cliente (seção 14).
- **Checkpoint:** `.local/hitl.sqlite` (mesma pasta protegida do banco), uma conexão por gate, `check_same_thread=False`.

### 3.4 Guardrails (R17, R18)

- **Escopo (R17):** o escopo de um agente é a lista de ferramentas concedidas no perfil (`tools`, `mcp`, `brains`) mais as ferramentas internas que o runtime acrescenta (leitura de artefatos, skills, delegação do gerente). A M5.1 transforma isso numa função pura `allowed_tools(actor, ctx) -> frozenset[str]`. Chamada fora do escopo = `guardrail_blocked` com `category: "excessive_agency"`, e o modelo recebe "Ferramenta fora do seu escopo." no lugar do resultado.
- **Entrada (R18):** prompt injection e jailbreak, na mensagem do usuário e em todo conteúdo que volta de ferramenta (injeção indireta: web, MCP, documentos).
- **Saída (R18):** vazamento do prompt de sistema, de segredos (chaves, tokens) e de dados de clientes; o texto é bloqueado ou mascarado antes de sair do `ResponsesLLM.call`.
- **Determinismo:** detectores por regra (lista de padrões e normalização de texto), sem modelo. O corpus de ataques e de perguntas legítimas fica versionado em `security/corpus/` e é a mesma fonte do painel de ataques (M5.4) e da bateria de red teaming (M6.2).
- **Falha fechada:** exceção num detector = bloqueio, `category: "guardrail_failure"`.

## 4. Contrato dos eventos de segurança (`seguranca/1`)

O envelope não muda (ADR-006): `{"type", "data", "time", "sequence"}`. Os tipos novos entram em `execution_log.RULES`, com `implementation`, `where` e `explanation` em pt-BR. Todo `data` de evento de segurança tem `"schema": "seguranca/1"`.

### 4.1 `hitl_requested`

| Campo | Tipo | Conteúdo |
|---|---|---|
| `gateId` | str | `uuid4().hex`, único no job |
| `threadId` | str | `"<runId>:<gateId>"` (checkpoint do LangGraph) |
| `action` | str | nome da ferramenta (`publish_quote`) |
| `actionLabel` | str | rótulo pt-BR (`"Emitir cotação"`) |
| `agentId`, `agent` | str | quem pediu |
| `arguments` | objeto | o payload da ação (`{"arguments", "context"}`, seção 3.3) com a máscara da seção 4.4 |
| `argsDigest` | str | 16 primeiros hex do SHA-256 do JSON canônico (`sort_keys`, sem espaços) do payload **sem** máscara |
| `expiresAt` | float | epoch em segundos |
| `reviewer` | str | `"hitl-review-graph@a7b5777"` |

### 4.2 `hitl_decided`

`gateId`, `threadId`, `action`, `actionLabel`, `agentId`, `agent` (iguais aos do pedido) e:

| Campo | Tipo | Conteúdo |
|---|---|---|
| `decision` | str | `"approved"`, `"rejected"` ou `"expired"` |
| `decidedBy` | str | usuário do login, `"operador-local"` ou `"sistema"` (falha fechada, prazo) |
| `decidedAt` | float | epoch em segundos |
| `reason` | str ou null | texto livre do humano (até 500 caracteres, sem HTML) ou o motivo do sistema |

### 4.3 `guardrail_blocked`

| Campo | Tipo | Conteúdo |
|---|---|---|
| `stage` | str | `"input"`, `"output"` ou `"tool"` |
| `category` | str | `"prompt_injection"`, `"jailbreak"`, `"system_prompt_leak"`, `"secret_leak"`, `"customer_data_leak"`, `"excessive_agency"` ou `"guardrail_failure"` |
| `outcome` | str | `"blocked"` (nada passou) ou `"masked"` (passou com máscara) |
| `rule` | str | identificador estável da regra (`"inj-001"`), usado pelos testes e pelo painel |
| `reason` | str | motivo público em pt-BR, mostrado no Watch & run e no chat |
| `agentId`, `agent` | str ou null | null quando é a mensagem do usuário |
| `tool` | str ou null | ferramenta pedida, em `excessive_agency` |
| `excerpt` | str ou null | trecho da **entrada** com máscara, até 160 caracteres; sempre null em `stage: "output"` |

### 4.4 O que nunca vai cru num evento

Cada `emit` grava no SQLite e o job inteiro vai pelo SSE, então:
- **Saída bloqueada:** o texto bloqueado não vai em evento nenhum (nem em `reply`, `agent_completed` ou `step_completed`); vai o texto já mascarado ou o aviso.
- **Máscara de argumentos e trechos:** CPF, placa, e-mail, telefone e qualquer valor que pareça segredo (`sk-…`, `Bearer …`, chaves de alta entropia) viram `***` com os 2 últimos caracteres. A função de máscara é uma só, em `security/masking.py`, usada por `hitl_requested.arguments` e `guardrail_blocked.excerpt`.
- O prompt de sistema e as instruções do agente nunca entram em evento de segurança.

### 4.5 Status terminal `blocked`

Quando o guardrail bloqueia a **mensagem do usuário** no início do job, o job termina com `status: "blocked"` e `error` igual ao `reason`, sem rodar nenhum agente. Os outros bloqueios (no meio da execução) não mudam o status: o job segue e termina `completed` ou `failed` como hoje. Quem lê status (`execution_history`, `conversation_store`, `static/app.js`) trata `blocked` como terminal e não concluído.

### 4.6 Endpoint da decisão humana

`POST /api/jobs/<jobId>/gates/<gateId>`, com as mesmas proteções dos outros POST (host, origem e login).

- **Entrada:** `{"decision": "approve" | "reject", "argsDigest": "<o do evento>", "reason": "<opcional, até 500>"}`
- **200:** `{"gateId", "decision": "approved" | "rejected", "decidedBy", "decidedAt"}`
- **400** `{"error": "Decisão inválida."}`: corpo fora do formato.
- **404** `{"error": "Aprovação não encontrada."}`: job ou gate inexistente.
- **409** `{"error": "Esta aprovação já foi decidida ou expirou."}`: gate não pendente.
- **409** `{"error": "Os dados da ação mudaram; recarregue antes de decidir."}`: `argsDigest` diferente.

A decisão vale uma vez; a segunda chamada recebe 409.

## 5. Frontend

- **Stack:** página única em JavaScript puro, sem build: `static/index.html`, `static/app.js`, `static/style.css`, servidos pelo `server.py`. O Watch & run e o chat consomem o SSE de `/api/jobs/<id>/events` e renderizam os eventos pelo `type`.
- **Páginas fora de `static/`:** a tela de login é a string `site_access.LOGIN_HTML`; a página de retorno do OAuth é montada em `server.py` (`/auth/callback`); `static/architecture.html` é **gerado** por `scripts/build-architecture.sh` (Archify) a partir de `architecture/agentsim.architecture.json` e nunca é editado à mão.
- **O que é de quem:**
  - `frontend-dev-senior`: `static/` (menos `architecture.html`), o conteúdo das strings HTML de página (`LOGIN_HTML` e a página do `/auth/callback`, com o `Content-Type` desta última), o passo de pós-processamento do HTML gerado em `scripts/build-architecture.sh`, e os testes de tela em `tests/`.
  - `backend-dev-senior`: todo o resto, inclusive rotas, SSE, eventos e o contrato que a tela consome.
  - A tela consome só o contrato: os eventos da seção 4 e os endpoints dos desenhos. Ela não inventa campo.
- **Base visual** (M3.6, ADR-028): variáveis CSS em `:root` de `static/style.css` para fonte, cores de base, raios e espaçamento (`--font-sans`, `--color-text`, `--color-primary`…, `--space-1` a `--space-5`), com os valores que a tela já usava, e as cores dos estados de segurança `--state-<estado>-fg|bg|border` para `pending`, `approved`, `rejected`, `expired`, `blocked` e `masked` (contraste de texto de pelo menos 4,5:1 e de borda de pelo menos 3:1). Tela nova usa as variáveis, nunca um hex solto, e nunca usa só a cor como sinal de estado.
- **Idioma:** interface em pt-BR (R14): a M3.3 traduz o cenário da cotação, e o resto da tela fica com a tarefa de tradução pedida na rodada de 2026-12-08. Os nomes das funcionalidades ("Motor Coach", "Watch & run", "Brain") ficam em inglês, como nomes próprios (ADR-027, pergunta P17). O rodapé da licença (ADR-008) fica em toda página, inclusive no login e no retorno do OAuth.

## 6. Convenções

- **Nomes:** código, identificadores e chaves JSON em inglês, em camelCase nas chaves JSON (como o original); texto para o usuário, mensagens de erro, motivos e documentação em pt-BR.
- **Respostas de erro da API:** `{"error": "<mensagem em pt-BR>"}` com o status: 400 entrada inválida, 403 host ou origem recusados, 404 não encontrado, 409 conflito de estado (novo, para o gate). O código original responde em inglês; mensagens novas em pt-BR, e a M3.3 traduz as antigas que aparecem na tela.
- **Transações:** o estado (`read`/`save`) passa pelo `server.LOCK`; stores novos abrem uma conexão SQLite por operação (`with connect()`) e não compartilham conexão entre threads, exceto o checkpointer do gate (`check_same_thread=False`, uma conexão por gate).
- **Data, hora e fuso:** epoch em segundos (`float`, `time.time()`) nos eventos e no banco, como o original; UTC. A tela mostra em `America/Sao_Paulo`. Código novo recebe o relógio por parâmetro (`clock: Callable[[], float] = time.time`).
- **Dinheiro:** `Decimal`, arredondamento `ROUND_HALF_UP` em 2 casas, como `brain.quote`; no JSON, string com 2 casas (`"1234.50"`) e o campo `currency` (`"BRL"` no cenário da Seguradora Ipê). A tela formata `R$ 1.234,50`.
- **Identificadores:** `str(uuid.uuid4())` para jobs, como hoje; `uuid4().hex` para gates.
- **Configuração e segredos:** variáveis `AGENTSIM_*`; segredos só em `.local/` (arquivos do dono) ou no `.env` ignorado; nunca no repositório. Testes usam valores falsos com prefixo `test-` (ex.: `sk-test-fake`).
- **Dados:** só sintéticos (R12), gerados com semente fixa. Os da Seguradora Ipê saem de `synthetic_insurer.py` para `examples/seguradora-ipe/` (contrato `seguradora-ipe/1`, ADR-020) e são lidos só por `synthetic_insurer.load`.
- **Brain:** os títulos e cabeçalhos de tabela que o código lê (`## Vehicles`, `## Partners`, `## Illustrations`, `## Palette`, `Model`, `Partner`…) são chaves e ficam em inglês; o texto corrido vai em pt-BR. A moeda vem do cabeçalho `Annual base (BRL)` (o legado `(EUR)` continua aceito), e o texto para gente sai de `brain.format_money` (`R$ 1.234,50`) (ADR-027).
- **Marcas:** "WABIX", "Wabix" e "AgentSim" são protegidas pela licença e nunca removidas (ADR-008). Marcas reais de seguradoras são proibidas (R11); a lista da M3.4 nunca inclui as protegidas.

## 7. Padrões de teste

### 7.1 Tipos e donos

| Tipo | O que é | Dono | Onde |
|---|---|---|---|
| Unitário | uma função ou classe, sem rede nem banco real (banco em arquivo temporário vale) | dev, com TDD | `tests/test_<modulo>.py` |
| Integração | caminho real entre módulos: servidor HTTP em `127.0.0.1` com porta efêmera, CrewAI com LLM roteirizado ou o fixture Responses local, SQLite temporário, grafo LangGraph real com checkpoint temporário | dev, com TDD | `tests/test_<assunto>.py` |
| Aceitação | caixa-preta: só HTTP e SSE de um servidor de verdade iniciado por fixture, com o fixture Responses local no lugar do provedor | QA | `tests/aceitacao/test_<id>_<assunto>.py` |

Os testes existentes (estilo `unittest`) ficam como estão; testes novos podem ser funções `pytest`.

### 7.2 Fixtures, fábricas e mocks

- **Fixtures** em `tests/conftest.py`: estado isolado (o padrão que os testes já usam: `server.DB`, `auth.LOCAL` e `server.JOBS` apontando para uma pasta temporária), o servidor de aceitação numa porta efêmera e o fixture Responses roteirizado. A aceitação importa o `server` só para iniciá-lo.
- **Fábricas:** funções simples em `tests/fabricas.py` (`agente(**campos)`, `time(**campos)`). Não usamos `factory_boy`: os dados são dicionários JSON, sem ORM.
- **Pode simular:** o provedor de modelo (de preferência pelo fixture HTTP local, não por `patch`), o relógio, `subprocess` do CLI `codex` e `shutil.which`.
- **Não pode simular:** o SQLite, a execução do CrewAI (use o LLM roteirizado), o pacote `security/` em testes de integração e de aceitação, o grafo do `hitl-review-graph` e os guardrails.

### 7.3 Determinismo

- **Relógio:** injetado (`clock=`) no código novo; `time-machine` onde não der para injetar. Nenhum teste espera o prazo real do gate: o prazo vem de configuração e o teste usa um prazo curto com relógio controlado.
- **Aleatoriedade:** `random.Random(semente)` explícito; nunca o `random` global no código novo.
- **Rede:** nenhuma chamada real. O contêiner de testes roda com `network_mode: none`; servidores de fixture escutam em `127.0.0.1` dentro do próprio contêiner.
- **Banco:** um arquivo SQLite temporário por teste; o checkpoint do gate também.
- **Ordem:** os testes não dependem da ordem; o `pytest-randomly` passa a valer na F0.7, que primeiro roda a suíte com algumas sementes e corrige o que depender da ordem (a F0.4 só registra a linha de base). A semente sai no cabeçalho e reproduz com `--randomly-seed=<n>`; `-p no:randomly` desliga o plugin (os dois conferidos no contêiner de testes em 2026-12-08, com `pytest-randomly` 3.x).
- **Guardrails:** sem modelo (ADR-017); o corpus versionado é a entrada dos testes.
- **`hypothesis`:** perfil `agentsim` no `tests/conftest.py` (F0.6): `derandomize=True`, `database=None` (o `/src` é só leitura) e `deadline=None`.

### 7.4 Testes de aceitação

- **Onde:** `tests/aceitacao/test_<id>_<assunto>.py`, com o ID da tarefa em minúsculas e `_` no lugar do ponto (`test_m4_2_pausa.py`). Cada teste leva o ID do desenho no nome: `test_A4_2_1_pausa_antes_de_emitir`.
- **Marca de pendente:** `@pytest.mark.aceitacao` e `@pytest.mark.xfail(strict=True, raises=AssertionError, reason="pendente: <ID>")`. Com `strict`, um teste que passa ainda marcado quebra a execução. Com `raises=AssertionError`, só a asserção falha conta como esperada: erro de fixture, de importação ou de configuração aparece como erro. O dev tira a marca no PR que implementa a tarefa.
- **Guarda** (ADR-029): o teste de aceitação de um comportamento que já vale no `main` e que a tarefa não pode quebrar (ex.: o A3.5-5, `LICENSE` igual ao do upstream) leva só `@pytest.mark.aceitacao`, sem `xfail`: com `strict`, a marca daria XPASS e quebraria a suíte. Quem classifica é o desenho, que escreve "(guarda)" no item A; o teste diz isso na primeira linha da docstring, depois do ID (`"""A3.5-5 (guarda): ...`). Um teste pendente que já passa no PR dos testes e não está marcado como guarda no desenho volta ao arquiteto: ou o desenho está errado, ou o teste não confere o que a tarefa muda.
- **Configuração** (`pyproject.toml`): `[tool.pytest.ini_options]` com `testpaths = ["tests"]`, `addopts = "-q --strict-markers --strict-config"`, `xfail_strict = true` e o marcador `aceitacao` registrado.
- **Comandos:**
  - portão antes do push e no CI: `scripts/check-all.sh` (build, `ruff`, `node --check` e suíte; últimas linhas `CHECK_ALL_SHA`, `CHECK_ALL_TREE` e `CHECK_ALL_EXIT`, que vão no corpo do PR; ADR-023)
  - os comandos manuais abaixo usam a imagem `agentsim-demo-test:local`; o `check-all.sh` usa `agentsim-demo-test:deps-<resumo>` (F0.9, ADR-024), e o CI, `agentsim-demo-test:ci`
  - suíte inteira: `scripts/compose.sh -p agentsim-test -f compose.test.yaml run --rm testes`
  - só aceitação: `scripts/compose.sh -p agentsim-test -f compose.test.yaml run --rm testes python -m pytest -m aceitacao`
  - sempre `python -m pytest`, como o `command` do `compose.test.yaml`: o `pytest` puro não põe `/src` no `sys.path` e para no `import auth` do `tests/conftest.py` (`ModuleNotFoundError`, saída 4; conferido no contêiner de testes em 2026-12-08)
  - lint: `scripts/compose.sh -p agentsim-test -f compose.test.yaml run --rm testes ruff check .`
  - o CI roda os mesmos comandos (ADR-010).

## 8. Ferramentas

| Ferramenta | Motivo | Estado |
|---|---|---|
| `pytest` | executor único, roda os `unittest` existentes (ADR-009) | F0.1 |
| `ruff` (versão fixada no `requirements-dev.lock`) | lint; regras atuais do `pyproject.toml`, sem ampliar no código herdado | F0.1 |
| `node --check static/*.js` | sintaxe do frontend (já era a checagem do original); o Node já está na imagem | F0.1 |
| `time-machine` | relógio onde a injeção não alcança | F0.6 |
| `hypothesis` | guardrails: variações de ataque (caixa, acentos, espaços, Unicode) e perguntas legítimas que não podem ser bloqueadas; perfil determinístico (seção 7.3) | F0.6 |
| `pytest-randomly` | ordem aleatória | F0.7 |
| `coverage` | medir a cobertura da linha de base (manual, sem mínimo no CI; ADR-019) | F0.4 |
| `import-linter` | não adotado: recusa os módulos soltos da raiz; os contratos da seção 2 são um teste com `ast` (ADR-026) | — |
| `pyright` estrito, só em `security/` (`==1.1.414`) | tipos do código novo de segurança; o código herdado não entra; roda como teste da suíte, conferindo que analisou pelo menos um arquivo (ADR-026) | F0.6 |
| `mutmut` | mutação à mão, só em `security/`, no clone (mutar, rodar, `git checkout -- <arquivo>`) | sob demanda do revisor |
| `schemathesis` | não adotado: a API não tem OpenAPI; o contrato está nos desenhos e é conferido pela aceitação | — |
| `factory_boy` | não adotado (seção 7.2) | — |
| ferramenta `pre-commit` | não adotada; ganchos em `.githooks/` rodando no contêiner (ADR-011) | — |
| SAST, dependências e segredos | Security Gate (R20) | M6.1 |

## 9. Docker no Linux e no Windows

- `scripts/compose.sh` (F0.2, F0.9) roda `docker compose "$@"` quando o comando `docker` existe e `docker compose version` dá certo; senão, `wsl docker compose "$@"` (com `wsl env AGENTSIM_TEST_TAG=<tag>` quando a variável existe, premissa a confirmar numa máquina Windows); `docker` sem `compose` e sem `wsl` sai com 127 e a mensagem.
- **Imagem de testes por conteúdo** (F0.9, ADR-024): `compose.test.yaml` usa `agentsim-demo-test:${AGENTSIM_TEST_TAG:-local}`; o `scripts/test-image-tag.sh` dá a tag (`deps-` + resumo de `Dockerfile`, `requirements.lock` e `requirements-dev.lock`), e o nome do projeto continua fixo (`agentsim-test`): um nome por execução deixaria um pod vazio por execução no `podman-compose`. Todo comando de Docker deste documento, do README e dos ganchos passa por ele, sempre com `-p <nome>` explícito (o WSL não repassa variáveis de ambiente).
- O `compose.yaml` de produção não muda; os testes usam `compose.test.yaml`.
- O `docker` pode ser o Podman sem root (com `podman-compose` atrás do `docker compose`), em que o contêiner roda com o UID do usuário. A imagem de testes não pode depender de rodar como root nem de um UID fixo.

## 10. Ganchos de git

- `.githooks/pre-commit` (F0.5, ADR-025): sai com 0 sem rodar nada se todos os arquivos do commit são de `docs/` ou `.claude/agent-memory/` (lista vazia não conta); senão, com a tag do `test-image-tag.sh`, roda `build`, `ruff check .` e `node --check` no contêiner.
- `.githooks/pre-push`: lê as refs do stdin; uma ref cujos commits ainda fora do remoto (`git log --name-only <sha> --not --remotes=<remoto>`) só têm documentação não exige nada; as outras exigem que o SHA enviado seja o HEAD e rodam o `scripts/check-all.sh` inteiro, saindo com o código dele (o 3, árvore suja, barra).
- `.gitattributes`: `.githooks/* text eol=lf`.
- Ativação, uma vez por clone: `git config core.hooksPath .githooks` (no README).
- Nunca `--no-verify` por falta de sub-rede no Docker: `docker network prune -f` pelo mesmo Docker e de novo.

## 11. CI

- `.github/workflows/ci.yml`, workflow `CI`, job `testes` (nome do check obrigatório da F0.3).
- Gatilhos: `pull_request` (sempre) e `push` no `main` com `paths-ignore: ["docs/**", ".claude/agent-memory/**"]`.
- `concurrency: {group: ci-${{ github.ref }}, cancel-in-progress: true}`.
- Constrói a imagem do estágio `test` com cache do Buildx (`type=gha`) e roda `scripts/check-all.sh --no-build` (seção 7.4, ADR-023), que passa pelo `scripts/compose.sh`.
- O Security Gate (M6) entra como jobs novos no mesmo workflow ou num workflow irmão, definido no desenho da M6.1.

## 12. TDD no projeto

1. Commit `test:` com os testes `D` do desenho e os esqueletos do contrato, que levantam `NotImplementedError`; os testes falham pelo motivo certo.
2. Commits `feat:` e `fix:` até tudo passar.
3. Commit `refactor:`, se houver.
- Os testes de aceitação do QA entram antes, num PR próprio, marcados como pendentes (seção 7.4), menos as guardas, que entram sem marca; o dev tira a marca no PR da tarefa.
- O que não cabe no TDD clássico (workflow do CI, compose, scripts) é testado como o desenho mandar: em geral, uma simulação dos cenários de falha (ex.: um teste quebrado de propósito deixa o job vermelho).
- O gancho de pre-commit roda só o lint, então o commit `test:` vermelho passa; o pre-push e o CI rodam a suíte.

## 13. Política de merge

Sempre merge commit (`gh pr merge --merge`), nunca squash nem rebase (ADR-018).

## 14. Pendências desta base

**Pedidos de tarefa ao project-manager:**
1. **Dependência no plano:** a F0.1 passa a depender da F0.2 (o CI roda o contêiner de testes, ADR-010).
2. **Ganchos de git** (`.githooks/pre-commit` e `pre-push` pelo `scripts/compose.sh`, seção 10) — backend, depois da F0.2.
3. **Ferramentas de qualidade do pacote `security/`** (os contratos da seção 2, que passaram de `import-linter` para um teste com `ast` na F0.6, ADR-026; `pyright` estrito em `security/`, `time-machine`, `hypothesis`) — backend, depois da F0.1 e antes da M4.1 e da M5.1.
4. **`pytest-randomly`** — qa ou backend, depois da F0.4.
5. **Atualização do CrewAI e do lock** (ADR-013): aprovada pelo operador em 2026-12-08; é a F0.8, pré-requisito da M4.1 e da M5.2.
6. **Base visual** (variáveis CSS em `:root` para cores, fonte e espaçamento, com os estados de segurança) — ux, antes da M4.3 e da M5.4.

**Perguntas em aberto (para o cliente, pelo project-manager):**
- **Quem aparece como autor da decisão HITL na demo local:** suposição `operador-local` (sem login). Alternativa: pedir um nome ao aprovar, ou ligar o login da ADR-005 na demo.
- **Prazo do gate HITL:** suposição de 300 s, com a ação negada ao expirar. Se o cliente quiser esperar sem prazo, o envoltório espera até o fim do orçamento do agente, e o `expired` só aparece quando o job acaba.
- **Texto do crédito do operador** (M3.5): suposição no desenho da M3.5.

**Pedidos da rodada de 2026-12-08 (desenhos da F0.9, F0.5, F0.6, M3.3 e M3.6):** dependências F0.5 → F0.9 e M3.3 → M3.4 (a F0.9 depende da F0.1, já mesclada); e uma tarefa nova de tradução do resto da interface para pt-BR (R14).

**Premissas a confirmar:** o `wsl env VAR=valor docker compose` repassa a tag (F0.9, sem máquina Windows); a suíte passa sem rede (F0.2, primeiro teste); o registro de `review_graph.state.Diff` em `allowed_msgpack_modules` silencia o aviso do LangGraph sem quebrar a retomada (M4.1, primeiro teste); o `max_execution_time` do CrewAI conta a espera humana (M4.2).
