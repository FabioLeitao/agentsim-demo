---
name: aceitacao-cli-e-marcas
description: Aceitação por CLI (M3.2) e varredura de marcas (M3.4) no agentsim-demo — como falhar pelo motivo certo e onde a lista de marcas pode morar
metadata:
  type: project
---

- **Aceitação por CLI** (ex.: `synthetic_insurer.py`): subprocesso `sys.executable <script>` com `cwd` na raiz e sempre `--out <tmp>` (o repo fica só leitura no contêiner). Enquanto o script não existe, o `python` sai com 2 e "can't open file": todo teste que espera código 2 precisa conferir também algo do stderr ou do efeito, senão passa pendente (XPASS).
- **Marcas reais:** a lista de marcas só pode aparecer em `tests/aceitacao/test_m3_4_marcas.py`, que é o único arquivo do QA no `EXCLUDED` do `tests/test_marcas_reais.py` do dev. Nada de marca no `conftest.py`, em helper ou em outro teste.
- `/api/brains` devolve o Markdown dos Brains; a paleta e a tabela Partners se leem pela seção `## <nome>` do Markdown.
- O `tests/conftest.py` do #32 (fixture `servidor_aceitacao`) e o da F0.2 (#33, fixture autouse de `auth.LOCAL`) são diferentes: quem mesclar por último resolve o conflito juntando os dois. Por isso só o PR que usa a fixture leva a cópia idêntica do #32.

**Why:** aprendido na preparação da M3.2 e da M3.4 (2026-12-08).
**How to apply:** nas próximas aceitações por CLI e em qualquer teste que precise citar marca real.
