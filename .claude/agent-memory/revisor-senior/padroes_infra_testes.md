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
- **`.gitattributes` não tem `*.sh text eol=lf`** (lacuna do `main`). Script `.sh` novo executado no contêiner pelo bind mount quebra num checkout Windows com CRLF: apontar como sugestão até alguém corrigir.
