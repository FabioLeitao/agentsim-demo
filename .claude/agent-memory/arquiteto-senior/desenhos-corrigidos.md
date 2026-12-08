---
name: desenhos-corrigidos
description: Desenhos do agentsim-demo que precisaram de revisão depois de entregues, e o motivo (para não repetir o erro)
metadata:
  type: project
---
- **F0.1 (revisado em 2026-12-08, ao desenhar a F0.4):** o passo de contagem usava `pytest --collect-only -q`; com o `-q` do `addopts`, vira `-qq` e o total não é impresso. Trocado por `--collect-only` sem `-q`. Lição: conferir no contêiner a saída exata de todo comando cujo texto o desenho manda ler.
- **Base M3.1, seção 7.3:** prometia que a F0.4 provaria a ordem aleatória sem a ferramenta instalada, e o comando da semente estava errado (`-p "randomly_seed=…"`; o certo é `--randomly-seed=<n>`). Movido para a F0.7.
- **Protótipo da M3.4:** eu ia afirmar que o base64 do `static/architecture.html` casava `\baxa\b`; não casava (o `grep -i` sem limite de palavra é que achou). Lição: rodar a regex exata antes de citar um falso positivo.

**Why:** erros de premissa descobertos depois custam revisão e retrabalho do dev.
**How to apply:** antes de gravar um comando ou uma regra num desenho, rodar no contêiner do projeto e colar o resultado. Ver [[pontos-frageis]].
