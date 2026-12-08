---
name: desenhos-corrigidos
description: Desenhos do agentsim-demo que precisaram de revisão depois de entregues, e o motivo (para não repetir o erro)
metadata:
  type: project
---
- **F0.1 (revisado em 2026-12-08, ao desenhar a F0.4):** o passo de contagem usava `pytest --collect-only -q`; com o `-q` do `addopts`, vira `-qq` e o total não é impresso. Trocado por `--collect-only` sem `-q`. Lição: conferir no contêiner a saída exata de todo comando cujo texto o desenho manda ler.
- **Base M3.1, seção 7.3:** prometia que a F0.4 provaria a ordem aleatória sem a ferramenta instalada, e o comando da semente estava errado (`-p "randomly_seed=…"`; o certo é `--randomly-seed=<n>`). Movido para a F0.7.
- **Protótipo da M3.4:** eu ia afirmar que o base64 do `static/architecture.html` casava `\baxa\b`; não casava (o `grep -i` sem limite de palavra é que achou). Lição: rodar a regex exata antes de citar um falso positivo.

- **F0.2 (revisado em 2026-12-08, revisão do PR #33):** o `tmpfs: ["/tmp"]` foi testado só no Podman; o Docker Engine monta `noexec` e os falsos do D0.2-5 não executam (→ `/tmp:exec` + teste no `/proc/mounts`). O "sem `env_file`, o `.env` nunca entra" prometia mais do que garantia: o `./:/src:ro` deixa os ignorados legíveis, e o `litellm` carrega o `/src/.env` via `python -c`. E o desenho não previa o `scripts/check-all.sh` que o operador exige, nem que o lint só sai 0 com as correções da F0.1 (movidas para a F0.2). Lição: opção de contêiner com padrão diferente entre Podman e Docker Engine tem de ser explícita no YAML e ter um teste que a leia de dentro; e cada PR precisa sair com `CHECK_ALL_EXIT=0`, então o lint herdado tem de estar limpo na tarefa que cria o portão.
- **M3.4 (revisado em 2026-12-08, ao desenhar a M3.3):** o A3.4-2 fixava o sufixo "· Motor Quote" do nome dos times, que a M3.3 traduz. Passou a conferir o `quotePartner` e o prefixo. Lição: um teste de aceitação confere o que a tarefa garante (a marca), não um texto que outra tarefa vai mudar.
**Why:** erros de premissa descobertos depois custam revisão e retrabalho do dev.
**How to apply:** antes de gravar um comando ou uma regra num desenho, rodar no contêiner do projeto e colar o resultado. Ver [[pontos-frageis]].
