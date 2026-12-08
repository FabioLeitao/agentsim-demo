---
name: aceitacao-convencoes
description: Convenções da aceitação no agentsim-demo — fixture servidor_aceitacao, extração de rodapé, guarda sem xfail, como rodar antes da F0.2
metadata:
  type: project
---

- Fixture `servidor_aceitacao` em `tests/conftest.py` (não autouse): isola `server.DB`, `auth.LOCAL`, `server.JOBS` em `tmp_path`, tira `AGENTSIM_LOGIN_FILE`/`AGENTSIM_PUBLIC_URL` (sem login) e sobe `server.Handler` em 127.0.0.1:0. Devolve a URL base sem barra.
- O `conftest` também registra o marcador `aceitacao` por `pytest_configure`, para valer antes da F0.2 pôr o marcador no `pyproject.toml`.
- Decodifique `response.content` como UTF-8: `/auth/callback` responde sem charset.
- Item de aceitação que já passa antes da tarefa (ex.: A3.5-5, o `LICENSE` igual ao upstream) entra sem `xfail`, porque com strict ele daria XPASS e quebraria a execução; explique isso no PR.
- Sem rede no contêiner de testes: comparação com o upstream é feita pelo SHA-256 fixado no desenho, não por `git show wabix/main`.
- Até a F0.2 entrar no main (sem `compose.test.yaml`), rodei com a imagem do `Dockerfile` atual mais `pip install pytest` num `--target` em /tmp, com o repo montado ro em /src.

**Why:** registrado na preparação da M3.5 (2026-12-08).
**How to apply:** reutilizar a fixture e o padrão nas próximas tarefas; trocar o modo de rodar pelo da seção 7.4 da arquitetura assim que a F0.2 estiver no main.
