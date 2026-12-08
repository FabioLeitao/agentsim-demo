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
- **M3.5 (revisado em 2026-12-08, revisão do PR #32):** o Contrato não pedia charset; o `/auth/callback` responde `text/html` sem charset nem `<meta>` (mojibake no rodapé). Os estáticos também saem sem charset no header, mas têm `<meta charset>`: a regra é "header OU meta nos 1024 primeiros bytes". Lição: página que ganha texto acentuado tem de ter a declaração de charset conferida no contrato.
- **Base 7.4 (revisado em 2026-12-08):** o comando "só aceitação" usava `pytest` puro, que não põe `/src` no `sys.path` (falha no `import auth` do conftest, saída 4); o certo é `python -m pytest`, como o CMD do compose. E a 7.4 não previa teste de aceitação que já passa (virou a categoria "guarda", ADR-029). Lição: rodar no contêiner cada comando gravado na arquitetura.
- **M3.2 (revisado em 2026-12-08):** arquivos comparados byte a byte com o gerador precisam de `eol=lf` no `.gitattributes` (checkout no Windows com autocrlf).
**Why:** erros de premissa descobertos depois custam revisão e retrabalho do dev.
**How to apply:** antes de gravar um comando ou uma regra num desenho, rodar no contêiner do projeto e colar o resultado. Ver [[pontos-frageis]].
