---
name: aceitacao-convencoes
description: Convenções da aceitação no agentsim-demo — fixture servidor_aceitacao, extração de rodapé, guarda sem xfail, rodar com python -m pytest
metadata:
  type: project
---

- Fixture `servidor_aceitacao` em `tests/conftest.py` (não autouse): isola `server.DB`, `auth.LOCAL`, `server.JOBS` em `tmp_path`, tira `AGENTSIM_LOGIN_FILE`/`AGENTSIM_PUBLIC_URL` (sem login) e sobe `server.Handler` em 127.0.0.1:0. Devolve a URL base sem barra.
- O marcador `aceitacao` vem do `pyproject.toml` (F0.2, já no main). Não registre o marcador no `conftest`.
- Decodifique `response.content` como UTF-8: `/auth/callback` responde sem charset.
- Item de aceitação que já passa antes da tarefa (ex.: A3.5-5, o `LICENSE` igual ao upstream) entra sem `xfail`, porque com strict ele daria XPASS e quebraria a execução; explique isso no PR.
- Sem rede no contêiner de testes: comparação com o upstream é feita pelo SHA-256 fixado no desenho, não por `git show wabix/main`.
- Rodar a aceitação no contêiner com `python -m pytest -m aceitacao` (o CMD do `compose.test.yaml`). O `pytest` puro quebra no `import auth` do `conftest`, porque `/src` não entra no `sys.path`; o comando da seção 7.4 da arquitetura diz `pytest`, divergência já levada ao arquiteto.

**Why:** registrado na preparação da M3.5 (2026-12-08) e atualizado na rodada de merge com a F0.2 no main (mesmo dia).
**How to apply:** reutilizar a fixture e o padrão nas próximas tarefas; rodar com `python -m pytest` enquanto o arquiteto não corrigir a 7.4.
