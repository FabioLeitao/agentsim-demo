---
name: pontos-frageis
description: Pontos frágeis do agentsim-demo (base M3.1 e rodada 2 de 2026-12-08) — crewai×hitl, msgpack, Podman×Docker, import-linter/pyright/hypothesis no contêiner, M3.3×M3.4, WSL
metadata:
  type: project
---
Achados da sondagem da base (M3.1, 2026-12-08), que não estão óbvios no código:

- `hitl-review-graph` v0.1.0 exige `mcp>=1.30`; `crewai==1.15.28` fixa `mcp~=1.28.1` → não instalam juntos. ADR-013 aceita pelo operador em 2026-12-08 ("passando pelos testes"): F0.8 troca só o CrewAI; a linha do hitl é da M4.1. A troca faz o `litellm` VOLTAR de 1.106.0 para 1.105.3 (resolução de 2026-12-08); provedor real só na L1.2.
- O `hitl-review-graph` é um grafo de revisão de **diff**, não um gate de ação genérico: a ação vira diff sintético (ADR-016). O `interrupt` tem texto fixo e o estado não guarda quem/quando → o registro auditável é o evento do AgentSim.
- `publish_quote()`/`calculate_quote()` não têm argumentos (leem `config`): sem o provedor de payload, o gate mostraria `{}`. Erro que quase passou na primeira versão da base.
- LangGraph 1.2.x avisa que desserializar `review_graph.state.Diff` do checkpoint será bloqueado no futuro → `allowed_msgpack_modules` (M4.1).
- Um teste (`test_remote_native_login_uses_device_flow_and_returns_code`) grava em `<repo>/.local/` → falha com código só leitura (F0.2 corrige).
- Docker Engine × Podman: o `tmpfs` do Docker Engine é `noexec` por padrão (o do Podman 5.4.2 não); máscara por montagem aninhada num bind `:ro` cria o ponto de montagem no HOST quando o caminho não existe (`.env`/`.local/` com dono 100000). Esta máquina só tem Podman: o que é do Docker Engine é premissa até o CI.
- O `litellm` chama `load_dotenv()` no import: por `python -c` com cwd `/src` ele carrega o `.env` do dev; `PYTHON_DOTENV_DISABLED=1` desliga (ADR-022). Sem `LITELLM_LOCAL_MODEL_COST_MAP=True`, o import tenta baixar a tabela de preços (espera e repete).
- O contêiner de testes não tem `git`; o `scripts/check-all.sh` roda no host e é testado com `git`/`docker` falsos (ADR-023).
- O `ruff` acha 5 erros no código herdado (a F0.2 corrige desde a revisão de 2026-12-08; não ampliar ignore).
- Risco aberto para a M4.2: o `max_execution_time` do CrewAI pode contar a espera humana do gate.
- A suíte nunca foi provada sem rede (tiktoken, telemetria do CrewAI) — D0.2-1.

- A M3.4 varre `docs/` (menos briefing, plano, decisões e o próprio desenho M3.4): desenhos e arquitetura NÃO citam marcas reais pelo nome, só "a lista da M3.4".
- `.claude/seguranca/snapshots/<sha>/` (ignorado pelo git) guarda cópias inteiras da árvore, e `.claude/revisao-cega/` os pareceres: todo teste que percorre o repositório por pastas tem de pular `.claude` inteira (pegou a M3.4).
- CPFs da M3.2 têm o 2º dígito verificador errado de propósito: a detecção/máscara de CPF da M5 não pode exigir DV válido.
- Com o `addopts = -q`, qualquer `pytest ... -q` vira `-qq` e some a linha "N tests collected" (pegou a F0.1).

- Sondagens de 2026-12-08 (rodada 2): o `import-linter` 2.17 recusa módulos soltos da raiz em `root_packages` (ADR-026, contratos por `ast`); o `pyright` sai com 0 e "0 errors" quando a pasta do `include` não existe (conferir `filesAnalyzed`); o `pyright` 1.1.414 do PyPI roda sem rede com o `node` da imagem; o `podman-compose` deixa um `pod_<projeto>` vazio por nome de projeto (nunca nome por execução); o `hypothesis` tenta gravar em `/src/.hypothesis` (só leitura).
- O `wsl <cmd>` passa a linha pelo shell do Linux: o `sh -c '…'` do `check-all.sh` pode ser reinterpretado. Não há Windows para testar (F0.9, premissa).
- M3.3 × M3.4 mexem nos mesmos arquivos (`pricing_demo`, os dois Brains de exemplo, `test_brain`, `brain.js`); as chaves do Brain (`## Vehicles`/`Partners`/`Palette`) ficam em inglês porque a aceitação da M3.4 e os bancos antigos dependem delas.
- O F0.1 (PR #38) fixa `agentsim-demo-test:local` no `ci.yml`; a F0.9 troca para `:ci` por variável.
- Comando que grava com `-o -` (ex.: `uv pip compile -o -`) cria um arquivo chamado `-` na raiz: use arquivo de `mktemp`.

**Why:** cada um desses virou premissa ou decisão nos desenhos; esquecer reabre retrabalho.
**How to apply:** ao desenhar M4.x/M5.x/M6.x, partir de `docs/arquitetura.md` seções 3 e 4 e conferir se a premissa já foi confirmada pelo dev (PR da F0.2, da M4.1). Ver [[desenhos-corrigidos]] quando houver revisões.
