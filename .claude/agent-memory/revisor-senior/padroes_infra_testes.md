---
name: padroes-infra-testes
description: Erros já vistos em PRs de contêiner de testes/compose do agentsim-demo e como conferi-los sem pôr o PR no disco
metadata:
  type: project
---

- **`tmpfs` difere entre Podman e Docker Engine.** O Docker Engine monta `HostConfig.Tmpfs` sempre com `noexec,nosuid,nodev` (moby `daemon/oci_linux.go`); o Podman desta base não põe `noexec`. Teste que cria executável em `/tmp` (TMPDIR) passa no Podman e falha no CI. Pedir `/tmp:exec` ou executáveis fora do tmpfs.
  **Why:** a máquina de dev só tem Podman; o CI (ADR-010) é Docker Engine. Visto na F0.2 (PR #33).
  **How to apply:** em todo PR que mexa no `compose*.yaml`, conferir opções de montagem contra o Docker Engine, não só contra a evidência do autor no Podman. Reproduzir passando o arquivo do SHA pelo stdin para `podman run --tmpfs /tmp:noexec,...`.
- **Antes da F0.1 não há workflow (`.github/` vazio):** a pré-checagem acusa "sem CI" e o `ci_local.py` responde "nenhum workflow" (determinístico, não repetir). Não é corrigível pelo autor: revisar inteiro, sem linha `CI local:`, e avisar quem chamou que a trava do merge barra até haver CI ou ordem do operador.
- **`.gitattributes` com `*.sh text eol=lf`** desde a F0.2 (D0.2-13): script `.sh` novo não precisa de nada além disso.
- **Credencial no contêiner:** o `tests/conftest.py` isola o `auth.LOCAL` só no que é lido na chamada. Num PR que crie um caminho derivado do `auth.LOCAL` no import, ou que faça um teste abrir `/src/.env`, `/src/.local`, `/src/data` ou `/src/secrets`, isso é bloqueante (ADR-022).
- **Vermelho sem `ci_local.py`:** `git archive <sha> <arquivos> | podman run -i --rm --network none --tmpfs /tmp:exec python:3.12-slim-bookworm sh -c 'mkdir /tmp/r && cd /tmp/r && tar x && ...'`. A raiz da imagem não aceita escrita. O lint por objeto vai pelo stdin: `git show <sha>:<f> | ruff check --stdin-filename <f> -`.
- **O `podman-compose` 1.3.0 propaga o código de saída** do `run` e do `build` (conferido): o `check-all.sh` não dá falso verde por ele.
- **Revisão `PENDING` de outro agente na mesma conta** (a cyber deixa comentário inline pendente): o `gh pr review` falha com "one pending review per pull request". Confira `state: PENDING` em `gh api .../pulls/<n>/reviews` antes de publicar. Não apague nem envie a revisão dos outros. Publique como comentário e avise quem chamou que a trava só lê revisões.
