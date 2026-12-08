# Decisões técnicas — agentsim-demo

Registro de decisões (ADR). Cada decisão tem número, título, data, status, contexto, decisão, consequências e quem decidiu. Quem registra ou recusa é o arquiteto-senior; os outros agentes propõem. Uma decisão nunca é apagada: quando muda, ganha o status "substituída por ADR-NNN".

As decisões ADR-001 a ADR-008 vêm do projeto original (WABIX AgentSim, de Felippe da Silva Ferrão) e foram convertidas de `KnowledgeBase/ARCHITECTURE.md` e `KnowledgeBase/ORCHESTRATION.md` sem mudar o conteúdo; o texto original, em inglês, continua lá e prevalece em caso de dúvida. A partir da ADR-009, são decisões deste fork.

---

## ADR-001 — Navegador, servidor HTTP próprio em loopback e SQLite

- **Data:** 2026 (anterior ao fork) · **Status:** aceita · **Decidiu:** autor original
- **Contexto:** aplicação didática de um só usuário, para ensinar orquestração de agentes a quem não é técnico.
- **Decisão:** HTML/CSS/JavaScript no navegador → servidor HTTP Python próprio (`ThreadingHTTPServer`) em loopback → SQLite para configuração, histórico e conversas. As execuções reais rodam numa thread em segundo plano, e `/api/jobs/<id>/events` transmite instantâneos do job por SSE até o fim.
- **Consequências:** sem framework web e sem passo de build no frontend. Uma execução real por vez. Os jobs não sobrevivem a um reinício (`recover_jobs` marca como `interrupted`).

## ADR-002 — O CrewAI é dono da execução dos agentes

- **Data:** 2026 (anterior ao fork) · **Status:** aceita (versão do CrewAI revista pela ADR-013) · **Decidiu:** autor original
- **Contexto:** o produto mostra uma execução real, não uma simulação.
- **Decisão:** o CrewAI executa Agent/Task/Crew. Times com gerente usam `Process.hierarchical` com o gerente escolhido e uma única tarefa-objetivo; o caminho sequencial e o modo de um agente só continuam compatíveis. Cada agente tem o próprio adaptador `ResponsesLLM`, conexão e modelo. Os eventos públicos saem de subclasses (`orchestration.ObservedAgent`, `InteractionTool`), sem listener global.
- **Consequências:** o raciocínio privado do modelo nunca é exposto; só eventos públicos. Uma requisição que falha continua falha: nenhum resultado de demonstração é inventado.

## ADR-003 — Ferramentas e MCP só por concessão explícita

- **Data:** 2026 (anterior ao fork) · **Status:** aceita · **Decidiu:** autor original
- **Contexto:** agentes não podem ganhar ferramentas por descoberta.
- **Decisão:** o registro local protegido é a autoridade das conexões MCP e das credenciais. Descobrir uma ferramenta não a concede. Cada chamada confere a concessão ao agente, a revisão atual da ferramenta e da conexão e o esquema JSON da entrada. Editar ou remover uma definição revoga as permissões. Redirecionamentos e referências remotas de esquema são bloqueados. Os argumentos e resultados brutos de ferramentas externas ficam fora dos eventos da linha do tempo.
- **Consequências:** é a base sobre a qual a M5.1 (escopo por agente, R17) se apoia; a M5.1 acrescenta o bloqueio registrado, não substitui a concessão.

## ADR-004 — Credenciais em arquivos locais do dono, sem cifra

- **Data:** 2026 (anterior ao fork) · **Status:** aceita · **Decidiu:** autor original
- **Contexto:** aplicação de um só usuário em loopback.
- **Decisão:** as credenciais ficam em arquivos locais só do dono (`.local/`), não cifradas. O OAuth é um fluxo de cliente público dinâmico com state/nonce/PKCE e redirecionamento loopback exato. Nenhuma credencial ou código privado do Cortex/Codex é reaproveitado (R9).
- **Consequências:** o cofre cifrado (antiga M1.3) saiu do escopo do fork (cliente, 2026-12-08).

## ADR-005 — Implantação Docker protegida com login do dono

- **Data:** 2026-11-07 · **Status:** aceita · **Decidiu:** autor original
- **Contexto:** uso remoto autorizado pelo dono.
- **Decisão:** Nginx termina o HTTPS; uma porta de loopback do host chega à porta 8080 do contêiner. `AGENTSIM_PUBLIC_URL` libera só a origem configurada e exige `AGENTSIM_LOGIN_FILE`; `site_access` confere as credenciais com scrypt e emite tokens de sessão aleatórios em memória, com cookie Secure/HttpOnly/SameSite. Vários usuários nomeados compartilham o mesmo espaço de trabalho.
- **Consequências:** neste fork a demonstração é local (R10, P1); a implantação continua no código, mas não é usada. O "quem" das decisões HITL vem desse login quando ele existe (ADR-016).

## ADR-006 — Histórico de execução persistente e eventos públicos

- **Data:** 2026 (anterior ao fork) · **Status:** aceita · **Decidiu:** autor original
- **Contexto:** o usuário precisa rever o que os agentes fizeram.
- **Decisão:** a tabela SQLite `executions` guarda cada evento público e as tentativas falhas, interrompidas ou rejeitadas. Cada evento tem o envelope `{type, data, time, sequence}`, e `execution_log.enrich` acrescenta `implementation`, `where`, `explanation` e o `actor`.
- **Consequências:** os eventos de segurança deste fork usam o mesmo envelope e o mesmo caminho (ADR-015).

## ADR-007 — Política de skills por time, no escopo da execução

- **Data:** 2026 (anterior ao fork) · **Status:** aceita · **Decidiu:** autor original
- **Contexto:** comparar execuções com e sem skills sem apagar o registro global.
- **Decisão:** `skillsEnabled` no time; com `false`, `runtime.execute` clona só o estado da execução e limpa o catálogo e as atribuições de skill, registrando o evento `skill_policy`.
- **Consequências:** padrão a seguir: políticas da execução mudam uma cópia do estado, nunca o registro persistido.

## ADR-008 — Marca e atribuição preservadas pela licença

- **Data:** 2026 (anterior ao fork) · **Status:** aceita · **Decidiu:** autor original (licença "AgentSim Attribution and Brand Preservation License 1.0")
- **Contexto:** a licença do projeto exige o rodapé visível e a identificação WABIX/Wabix e AgentSim.
- **Decisão:** o rodapé "Created in 2026 by Felippe da Silva Ferrão - felippeferrao@wabix.net" e "Powered By Wabix" fica visível em toda interface; marcas WABIX/Wabix e AgentSim não são removidas, escondidas nem substituídas. Créditos adicionais são permitidos sem esconder os originais. Versões modificadas precisam dizer que foram modificadas e por quem, sem sugerir endosso do autor.
- **Consequências:** R13 e a M3.5. A varredura de marcas reais (M3.4) nunca remove "Wabix", "WABIX" nem "AgentSim".

---

## ADR-009 — pytest como executor da suíte; dependências de desenvolvimento em lock próprio

- **Data:** 2026-12-08 · **Status:** aceita · **Decidiu:** arquiteto-senior (M3.1)
- **Contexto:** a suíte original é `unittest` (`python -m unittest discover -s tests`); o plano pede `pytest` e `ruff` no CI (R1), e nenhum dos dois está no `requirements.lock`.
- **Decisão:** o `pytest` executa a suíte inteira, inclusive os testes `unittest` existentes, sem reescrevê-los. As ferramentas de desenvolvimento ficam em `requirements-dev.txt` (faixas) e `requirements-dev.lock` (versões exatas, `uv pip compile requirements-dev.txt -c requirements.lock --universal`), fora da imagem de produção. A configuração do pytest fica em `pyproject.toml`, com `xfail_strict = true` e `--strict-markers`.
- **Consequências:** sondagem de 2026-12-08 (contêiner `python:3.12-slim-bookworm`, código montado só leitura): o pytest coleta os 78 testes; 77 passaram e 1 falhou (`test_site_access.py::...::test_remote_native_login_uses_device_flow_and_returns_code`, porque grava em `<repositório>/.local/image-runtime` e o código estava montado só leitura; a F0.2 corrige o isolamento). O `ruff` atual acha 5 erros no código do `main` (2 `I001`, 1 `E731`, 2 `E701`), que a F0.1 corrige.

## ADR-010 — Testes num contêiner próprio, sem rede, e o CI roda o mesmo contêiner

- **Data:** 2026-12-08 · **Status:** aceita (premissa a confirmar na F0.2) · **Decidiu:** arquiteto-senior (M3.1)
- **Contexto:** R2 exige testes isolados, sem credencial real; o CI e a máquina precisam rodar as mesmas checagens.
- **Decisão:** um estágio `test` no `Dockerfile` (a imagem da aplicação mais o `requirements-dev.lock`) e um `compose.test.yaml` com o serviço `testes`, `network_mode: none`, código montado só leitura e variáveis falsas de provedor. Tudo passa por `scripts/compose.sh`. O workflow do CI (F0.1) constrói essa imagem e roda o mesmo comando.
- **Consequências:** a F0.1 passa a depender da F0.2 (pedido ao project-manager). Premissa a confirmar: a suíte passa sem rede (o `tiktoken`, a telemetria do CrewAI e o `kaleido` podem tentar a rede).

## ADR-011 — Ganchos de git que não travam documentação

- **Data:** 2026-12-08 · **Status:** aceita · **Decidiu:** arquiteto-senior (M3.1)
- **Contexto:** o gancho que sobe o Docker não pode travar commits só de plano, desenho ou memória.
- **Decisão:** scripts em `.githooks/` (ativados com `git config core.hooksPath .githooks`), não a ferramenta `pre-commit`. O `pre-commit` roda o lint no contêiner; o `pre-push` roda a suíte. Os dois saem sem rodar nada quando todos os arquivos são de `docs/` e `.claude/agent-memory/`.
- **Consequências:** o commit `test:` do TDD (testes vermelhos) não é barrado no commit, só no push. Nada precisa ser instalado na máquina além do Docker.

## ADR-012 — CI que não gasta cota à toa

- **Data:** 2026-12-08 · **Status:** aceita · **Decidiu:** arquiteto-senior (M3.1)
- **Decisão:** no `push` para o `main`, `paths-ignore: ["docs/**", ".claude/agent-memory/**"]`; os PRs rodam sempre o CI completo. `concurrency` por ref com `cancel-in-progress: true`. O job obrigatório se chama `testes` (é o nome que a F0.3 protege).
- **Consequências:** commits de rotina do PM e dos agentes não disparam o CI.

## ADR-013 — LangGraph e LangChain no mesmo processo do CrewAI, com o CrewAI 1.15.50

- **Data:** 2026-12-08 · **Status:** aceita · **Propôs:** arquiteto-senior (M3.1) · **Decidiu:** operador, em 2026-12-08 ("CrewAI 1.15.50: SIM, pode atualizar, passando pelos testes"; evento `coordenacao` do project-manager na issue #30)
- **Contexto:** sondagem de 2026-12-08: o `hitl-review-graph` v0.1.0 exige `mcp>=1.30`, e o `crewai==1.15.28` fixa `mcp~=1.28.1`; os dois não instalam juntos. O `crewai==1.15.50` aceita `mcp>=1.30,<2`, resolve com `langgraph 1.2.25` e `langchain-core 1.9.2`, e a suíte atual dá o mesmo resultado nas duas versões (77 de 78; a falha é da sondagem com o código só leitura). A sondagem incluiu `langchain>=1,<2`, que a decisão exclui.
- **Decisão:** atualizar o `crewai` para 1.15.50 e fixar o `hitl-review-graph` pelo commit `a7b57771d2a23c68588b25c9e20ebc6c60f60aa8` (URL do arquivo do commit, sem `git` na imagem). Tudo no mesmo processo. Descartada a alternativa de um serviço separado para o gate.
- **Consequências:** duas tarefas, nesta ordem: a F0.8 troca só o CrewAI e regenera os locks (a suíte inteira tem de passar igual, condição do operador); a M4.1 acrescenta a linha do `hitl-review-graph` e o adaptador. Resolução de 2026-12-08 a partir do lock do `main`: só o CrewAI muda 178 linhas do lock (`mcp` 1.28.1 → 1.30.0 e `litellm` 1.106.0 → 1.105.3); com o `hitl-review-graph`, 294. O `crewai` 1.15.50 com provedor real ainda não foi exercitado (vai para o roteiro da L1.2). Detalhes em `docs/arquitetura.md`, seção 3.2, e em `docs/desenho/F0.8.md`.

## ADR-014 — Pacote `security/` com fronteiras fixas

- **Data:** 2026-12-08 · **Status:** aceita · **Decidiu:** arquiteto-senior (M3.1)
- **Contexto:** o gate HITL e os guardrails precisam de um lugar único, testável e que o resto do código não contorne.
- **Decisão:** todo código novo de segurança fica no pacote `security/`. Só `security/hitl_gate.py` importa `langgraph` e `review_graph`; só `security/guardrails.py` importa `langchain*`; só `server.py` importa `security/hitl_decisions.py` (a decisão humana). O pacote não importa `server`, `runtime`, `orchestration`, `brain` nem `harness`: recebe `emit` e o relógio por parâmetro. Os contratos são conferidos pelo `import-linter`, e o pacote, pelo `pyright` estrito.
- **Consequências:** dois pontos de interceptação no código existente, cada um com uma única chamada: as ferramentas (`security.tool_policy.guard_tools`) e a fronteira do modelo (`runtime.ResponsesLLM.call`). As checagens estritas valem só para `security/`; o código do original não é reformatado.

## ADR-015 — Contrato dos eventos de segurança, versão `seguranca/1`

- **Data:** 2026-12-08 · **Status:** aceita · **Decidiu:** arquiteto-senior (M3.1)
- **Decisão:** três tipos novos no envelope existente: `hitl_requested`, `hitl_decided` e `guardrail_blocked`, um status terminal novo de job, `blocked`, e o endpoint `POST /api/jobs/<jobId>/gates/<gateId>`. Os campos estão em `docs/arquitetura.md`, seção 4. Conteúdo bloqueado nunca vai cru no evento.
- **Consequências:** M4.2, M4.3, M4.4, M5.1 a M5.4 e M6.2 seguem esse contrato. Uma mudança incompatível vira `seguranca/2` e um ADR novo.

## ADR-016 — Gate HITL: a ação vira um diff sintético revisado pelo `hitl-review-graph`

- **Data:** 2026-12-08 · **Status:** aceita (pausa e retomada confirmadas na sondagem de 2026-12-08; o registro do tipo `Diff` em `allowed_msgpack_modules` é o primeiro teste da M4.1) · **Decidiu:** arquiteto-senior (M3.1)
- **Contexto:** o `hitl-review-graph` v0.1.0 revisa diffs de código; o nó `human_gate` chama `interrupt()` e o estado é salvo por `SqliteSaver`. O cliente decidiu usar o grafo como está, sem esperar a hitl-review-graph#19 (P7).
- **Decisão:** a ação sensível (nome e argumentos) vira um diff sintético `+++ b/acao/<acao>.json`, e o adaptador chama `create_review_graph(checkpointer=SqliteSaver(...))` com `thread_id = "<runId>:<gateId>"`. A execução para no `interrupt`; a decisão humana retoma o mesmo thread com `Command(resume="approve"|"reject")`. O registro auditável (quem, quando, ação, decisão) é o evento `hitl_decided` do AgentSim, ligado ao checkpoint pelo `threadId`, porque o estado do grafo v0.1.0 não guarda quem nem quando. Quem decide é o usuário do login (ADR-005) ou `operador-local` sem login (suposição; pergunta ao cliente). O que o humano vê e assina é o payload da ação, montado por um provedor que a camada de execução passa ao gate, porque as ferramentas sensíveis podem não ter argumentos (`publish_quote()`). Erro no gate = ação negada.
- **Consequências:** o `hitl-review-graph` fica fixado por commit. Com um provedor de modelo, os nós de revisão poderão comentar a ação; sem provedor (padrão e CI), eles não fazem nada e só o gate humano age.

## ADR-017 — Guardrails determinísticos em duas fronteiras, com falha fechada

- **Data:** 2026-12-08 · **Status:** aceita (o `RunnableLambda` do `langchain-core` 1.9.2 rodou dentro do ambiente do CrewAI 1.15.50, sem modelo, na sondagem de 2026-12-08) · **Decidiu:** arquiteto-senior (M3.1)
- **Contexto:** os agentes são do CrewAI, não da LangChain; o CI roda sem modelo real (P8).
- **Decisão:** os guardrails são uma cadeia de `Runnable` do `langchain-core` (detectores determinísticos, por regra), chamada em dois pontos: a mensagem do usuário no início do job e cada entrada e saída do modelo em `runtime.ResponsesLLM.call`. O escopo de ferramentas é conferido no pedido de chamada do modelo e no envoltório das ferramentas. Exceção num detector = bloqueio. Os ataques de exemplo ficam num corpus versionado, usado pelos testes, pelo painel da M5.4 e pela bateria da M6.2.
- **Consequências:** nenhum guardrail depende de modelo no CI. Um classificador por modelo, se vier, é opcional e fica fora do CI.

## ADR-018 — Merge sempre por merge commit

- **Data:** 2026-12-08 · **Status:** aceita · **Decidiu:** arquiteto-senior (M3.1)
- **Decisão:** `gh pr merge --merge`, nunca squash nem rebase.
- **Consequências:** a ordem dos commits (`test:` → `feat:`/`fix:` → `refactor:`) fica no histórico como prova do TDD.

## ADR-019 — Piso do número de testes conferido pela própria suíte

- **Data:** 2026-12-08 · **Status:** aceita · **Decidiu:** arquiteto-senior (F0.4)
- **Contexto:** o T0.3 pede que o número de testes do `main` não caia. O CI (F0.1) só informa a contagem; uma regra no workflow ficaria fora do pre-push e da máquina do dev. Com o `-q` do `addopts`, `pytest --collect-only -q` não imprime o total.
- **Decisão:** o piso fica em `tests/linha_de_base.json` (`testsCollected`) e é conferido por `tests/test_linha_de_base.py`, que conta os testes num subprocesso com `pytest.main` e um contador no gancho `pytest_collection_finish`, independente de como a suíte de fora foi chamada. Baixar o piso exige mudar o arquivo no PR, com o motivo. A cobertura é medida com o `coverage` (no `requirements-dev.lock`) e registrada em `docs/linha-de-base.md`, sem mínimo exigido.
- **Consequências:** a regra vale no CI, no pre-push e na máquina, sem mudar o workflow. Cada execução da suíte coleta duas vezes (poucos segundos a mais).

## ADR-020 — Dados da Seguradora Ipê: gerador determinístico e não coincidência por construção

- **Data:** 2026-12-08 · **Status:** aceita · **Decidiu:** arquiteto-senior (M3.2)
- **Contexto:** R12 pede dados sintéticos, reproduzíveis e sem dado pessoal real, num repositório público; três marcos (M3.3, M4.2, M5) consomem os mesmos dados.
- **Decisão:** um módulo de biblioteca padrão, `synthetic_insurer.py`, com `render(seed)` (texto JSON canônico, um `random.Random(seed)` e datas a partir de uma data de referência fixa) e `load()` (o único leitor). Os arquivos da semente padrão ficam versionados em `examples/seguradora-ipe/`, e um teste confere que são iguais aos regerados. O CPF tem o 2º dígito verificador errado de propósito e o e-mail usa o TLD reservado `.example`: os dois não podem ser de ninguém. Nome e placa não têm garantia por construção; a guarda é a falta de ligação com dado real e uma lista de dados reais conhecidos no teste. Sem Faker e sem telefone ou endereço.
- **Alternativas descartadas:** Faker (dependência nova, saída que muda entre versões); gerar em tempo de execução (cada consumidor saberia o formato e a semente); CPF válido (pode ser de uma pessoa real).
- **Consequências:** um validador de CPF rejeita os do cenário; a detecção de CPF dos guardrails (M5) não pode exigir dígito verificador válido. Mudança incompatível do formato vira `seguradora-ipe/2`.

## ADR-021 — Varredura de marcas reais como teste da suíte

- **Data:** 2026-12-08 · **Status:** aceita · **Decidiu:** arquiteto-senior (M3.4)
- **Contexto:** R11 proíbe marca real em código, tela, dados e docs, e o T3.3 pede uma busca com a lista mantida no teste. A sondagem de 2026-12-08 achou três marcas do setor e uma paleta copiada do site de uma delas; palavras comuns ("ing", "progressive", "azul", "caixa") e o base64 embutido no HTML gerado dão falso positivo numa busca ingênua.
- **Decisão:** `tests/test_marcas_reais.py` percorre os arquivos de texto do repositório (sem depender do `git`, que não está no contêiner de testes), com a lista de regras no próprio teste: limite de palavra, siglas sensíveis à caixa, palavras comuns só na forma composta e URIs `data:` removidos antes de casar. As exceções são por arquivo, cada uma com o motivo: os documentos que enunciam a regra (briefing, plano, decisões, o desenho da M3.4), a própria lista e a aceitação do QA. A pasta `.claude` (memória, pareceres e cópias da árvore tiradas pelos agentes de revisão) fica fora do percurso inteira. Binários não são lidos; foram conferidos à mão uma vez (OCR, `strings`, conteúdo do zip e texto dos PDFs). Os parceiros da demonstração passam a ser "Corretora Aroeira" e "Corretora Jacarandá" (suposição, pergunta ao cliente), os mesmos da M3.2; a paleta passa a usar as cores do próprio AgentSim.
- **Alternativas descartadas:** `git grep` (sem `git` no contêiner e no CI ele roda dentro do contêiner); varrer só o que o `git` versiona (perderia o caso do dev); reescrever o histórico do git (repositório público).
- **Consequências:** os outros documentos de `docs/` não citam as marcas pelo nome. As marcas WABIX, Wabix e AgentSim nunca entram na lista (ADR-008). Marcas de veículos ficam permitidas até a resposta do cliente.

## ADR-022 — Isolamento do contêiner de testes: `/tmp` com `exec`, rede só com `lo` e o que se garante sobre os segredos do dev

- **Data:** 2026-12-08 · **Status:** aceita (premissa do Docker Engine a confirmar) · **Decidiu:** arquiteto-senior (revisão da F0.2, a partir da revisão do PR #33)
- **Contexto:** a revisão do PR #33 achou três lacunas do desenho da F0.2: o Docker Engine monta o `tmpfs` com `noexec` por padrão (o Podman não), e os programas falsos dos testes do `scripts/compose.sh` não executam; um `OSError` por timeout passava como "sem rede" com a rede só filtrada; e o `./:/src:ro` deixa o `.env`, a `.local/`, a `data/` e a `secrets/` do dev legíveis no contêiner. A sondagem de 2026-12-08 mostrou ainda que o `litellm` chama `load_dotenv()` ao ser importado e carrega o `/src/.env` quando chamado por `python -c` com `working_dir: /src`.
- **Decisão:** `tmpfs: ["/tmp:exec"]` (no `moby/sys/mount`, a última opção vence o `noexec` padrão; o Podman aceita a mesma opção), com um teste que lê o `/proc/mounts` e acusa `noexec`. O teste de rede confere `/sys/class/net` igual a `{lo}` e um `OSError` que não seja timeout. Sobre os segredos: `PYTHON_DOTENV_DISABLED=1` no serviço `testes`; uma fixture automática em `tests/conftest.py` aponta o `auth.LOCAL` (a única pasta de credenciais do código) para uma pasta temporária em todo teste; sem `env_file`; rede `none`. Fica como risco residual aceito: um teste que abra pelo caminho os arquivos ignorados pelo git em `/src` ainda os lê na máquina do dev; a regra é nenhum teste abri-los.
- **Alternativas descartadas:** mascarar `/src/.env` e `/src/.local` com montagens por cima (quando o caminho não existe, o motor cria o ponto de montagem no repositório do host: no Podman, um `.env` vazio e uma `.local/` com dono `100000`); copiar o código para a imagem do estágio `test` (o `.dockerignore` exclui `tests` para a produção, e cada execução exigiria reconstruir); montar uma lista de entradas do topo do repositório (layout plano, dezenas de módulos, lista que envelhece).
- **Consequências:** a primeira execução em Docker Engine (o CI da F0.1, ou antes, quem tiver o Docker Engine) confirma o `:exec`. Uma pasta nova de credenciais no código tem de passar pelo `auth.LOCAL` ou ganhar fixture própria.

## ADR-023 — `scripts/check-all.sh` como portão local e do CI

- **Data:** 2026-12-08 · **Status:** aceita · **Decidiu:** arquiteto-senior (revisão da F0.2)
- **Contexto:** o operador exige `CHECK_ALL_EXIT=0` do `scripts/check-all.sh` inteiro, no SHA exato, no corpo de todo PR, e o repositório não tinha esse script. O CI da F0.1 rodava os mesmos comandos um a um.
- **Decisão:** a F0.2 entrega um `scripts/check-all.sh` mínimo em POSIX `sh`: `build` do serviço `testes` (pulado com `--no-build`), `ruff check .`, `node --check` em `static/*.js` e a suíte, todos pelo `scripts/compose.sh`, sem parar no primeiro erro depois do build. Ele confere a árvore (`git status --porcelain --untracked-files=all`, fora a `.claude`) e termina com `CHECK_ALL_SHA`, `CHECK_ALL_TREE` e `CHECK_ALL_EXIT`; sai com 0 (tudo certo e árvore limpa), 1 (algum passo falhou), 3 (passos certos, árvore suja) ou 2 (uso). O CI da F0.1 chama `scripts/check-all.sh --no-build` depois de carregar a imagem pelo Buildx. As 5 correções do `ruff` saem da F0.1 e entram na F0.2, para o portão sair com 0 já no PR que o cria.
- **Alternativas descartadas:** deixar as correções na F0.1 (o PR da F0.2 não teria `CHECK_ALL_EXIT=0`); rodar o lint só nos arquivos alterados (baixa o rigor); incluir pyright, hadolint e shellcheck agora (fica para quando os achados herdados forem tratados).
- **Consequências:** qualquer checagem nova do portão entra no `check-all.sh`, e o CI a herda sem mudar o workflow. O desenho da F0.1 foi revisado (D0.1-3 a D0.1-6).
