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
- Há erros de `ruff` pré-existentes no `main` (ex.: E701 em `tests/test_site_access.py`); a correção é da F0.1, não misturar.
- Não existe `scripts/check-all.sh` neste repo; a verificação é a suíte e o lint no contêiner mais o `lint-here`.
