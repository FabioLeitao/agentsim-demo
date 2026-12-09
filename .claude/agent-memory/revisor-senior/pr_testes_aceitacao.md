---
name: pr-testes-aceitacao
description: O que procurar nos PRs de testes de aceitação do QA no agentsim-demo (xfail strict com raises=AssertionError, decode, visibilidade, guarda, memória do QA)
metadata:
  type: project
---

- **Pré-condição dentro do `xfail(raises=AssertionError)`:** um `assert status == 200` (ou outro assert de preparação) antes do assert do item faz um erro de configuração (303 para `/login`, 403 por `Host`, 404) sair como `xfail`. Peça `raise_for_status()`/`pytest.fail` e confira por leitura que cada página chega ao assert do item. Repetido no #37 (M3.4) e já no `main` (`test_m3_5_atribuicao.py:75`): é sugestão, não bloqueante, enquanto a convenção não mudar.
- **Regex com `\b` sobre JSON cru (`resposta.text`):** a quebra de linha vira `\n` de duas letras, e o `n` anula o `\b` da palavra seguinte. Uma marca no início de uma linha do Markdown passa. Peça a varredura das strings de `resposta.json()`.
- **Decode forçado (`content.decode("utf-8")`)** esconde uma página sem charset (ex.: `/auth/callback`, `server.py`, `text/html` sem charset). Peça o decode pelo charset declarado.
- **"Texto visível" só por texto:** um parser de HTML que não recusa `hidden`, estilo inline, `aria-hidden`, `<template>` ou `<noscript>` aprova um rodapé escondido.
- **Item que já passa antes da tarefa** (guarda) entra sem `xfail`: é aceitável quando declarado no PR, mas a 7.4 ainda não tem essa categoria (pedir ao arquiteto).
- **Memória do QA no PR:** costuma trazer procedimento obsoleto (o modo de rodar "antes da F0.2"). Vários PRs do QA criam os mesmos arquivos de memória, o que gera conflito add/add. Peça que alinhem a versão.

**Why:** visto nos PRs #32 (M3.5) e #37 (M3.4); os mesmos riscos se repetem em toda aceitação por HTTP.
**How to apply:** em todo PR `[testes <ID>]`, procure esses pontos antes de liberar.
