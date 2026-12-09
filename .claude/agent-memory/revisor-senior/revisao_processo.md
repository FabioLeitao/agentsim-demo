---
name: revisao-processo
description: Lições de processo da revisão no agentsim-demo — base que muda durante a revisão, lint por objeto, xfail de CLI
metadata:
  type: project
---

- **Busque o origin de novo logo antes de publicar** e refaça `git log <PR>..origin/main`. Outro PR pode entrar no meio da revisão: no PR #35, o #32 foi mesclado durante a revisão, trouxe memória idêntica e um `conftest` novo, e o PR passou a estar atrás do `main`.
  **Why:** o veredito libera o merge no modo autônomo, e a proteção do `main` não exige branch em dia (`strict: false`), então a combinação com o `main` pode entrar sem passar pelo CI.
  **How to apply:** se o `main` mudou algo que o diff toca ou usa, peça a atualização ou declare a exceção, com o motivo, na revisão e no relatório.
- **O `lint-here` lê a árvore no HEAD**, então rodá-lo no PR exige pôr o commit no disco do clone, o que é proibido. Faça o lint por objeto:
  - `git show <sha>:<arq> | ruff check --stdin-filename <arq> -`, e o mesmo com `ruff format --check`;
  - `pyright` no arquivo extraído para um `mktemp` com `trap`.
  Declare isso na revisão.
- **Aceitação de CLI em subprocesso:** o `python` sai com 2 quando o script não existe, o mesmo código de saída do `argparse`. Um teste pendente que confere só o código 2 passa por engano. Exija também a mensagem do argumento no stderr.
- **Não sugira `encoding="utf-8"` no lugar de `text=True`** num subprocesso Python: o filho escreve na codificação da localidade, que é a mesma que o `text=True` usa para decodificar.
- **Vermelho do `test:` com o `ci_local.py --commit` em rc=4 por concorrência:** o snapshot da cyber (`.claude/seguranca/snapshots/<sha>/`) e o `.ruff_cache` gravados por outro agente no clone compartilhado disparam o §4.1. A tentativa do revisor-cego conta no teto de 2 para o mesmo objetivo.
  **How to apply:** sem CI no commit `test:`, confira o vermelho por leitura (esqueleto com `NotImplementedError`, arquivos que o commit não toca) e registre como pendência, sem rodar o script de novo.
