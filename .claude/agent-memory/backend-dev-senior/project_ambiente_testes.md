---
name: project-ambiente-testes
description: Como rodar testes e lint do agentsim-demo no contêiner da F0.2, e pegadinhas do remoto e do lint pré-existente
metadata:
  type: project
---

Testes e lint rodam só no contêiner `testes` do `compose.test.yaml` (F0.2, ADR-010), pelo `scripts/compose.sh -p agentsim-test -f compose.test.yaml ...`. Sem rede e com `/src` só leitura: teste que grava no repositório tem de ser isolado (ex.: `patch.object(auth, "LOCAL", <tmp>)`).

**Why:** o CI (F0.1) e os ganchos (F0.5) usam o mesmo contêiner; o resultado não pode depender da máquina.

**How to apply:**
- O `main` local rastreia o remoto `wabix` (sem push). Branch a partir de `origin/main` e PR sempre com `--repo FabioLeitao/agentsim-demo`.
- O portão é `scripts/check-all.sh` (ADR-023): roda na árvore limpa, depois de commitar tudo (inclusive a memória), e as três linhas `CHECK_ALL_*` vão para o corpo do PR. A `.claude` fica fora da conferência da árvore.
- O `ruff check .` do `main` sai com 0 desde a F0.2; erro novo de `ruff` é falha nova. Os 4 `reportOperatorIssue` do pyright em `tests/test_site_access.py` e os 3 achados do hadolint no `Dockerfile` são pré-existentes (nomear, não esconder).
- O CI (F0.1, `.github/workflows/ci.yml`) chama o mesmo `check-all.sh --no-build`; o contrato do workflow é conferido por `tests/test_ci_workflow.py`. Ao trocar o SHA de uma ação, resolva a tag para o commit (`gh api repos/<ação>/git/ref/tags/<tag>`, tipo `commit`) e mantenha a versão no comentário.
- Prova do T0.1 é só local (ordem do operador): teste quebrado sem commit, `check-all` e `pytest` vermelhos; nunca push vermelho.
- `tests/conftest.py` já aponta o `auth.LOCAL` para `tmp_path` em todo teste (D0.2-10); teste novo não precisa do `patch` próprio, e nunca deve abrir `/src/.env`, `/src/.local`, `/src/data` nem `/src/secrets`.
- `ruff format --check .` NÃO faz parte do portão e o `main` tem arquivos sem formatar (19 em 2026-12-08); formate só os seus arquivos com o `ruff` do host (mesma versão do contêiner) e nunca os testes de aceitação do QA.
- Arquivos gerados que vão para o repositório (ex.: `python synthetic_insurer.py` da M3.2) se geram no host, porque o `/src` do contêiner é só leitura; a conferência byte a byte roda no contêiner.
