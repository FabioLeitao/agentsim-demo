---
name: pr-testes-aceitacao
description: O que procurar nos PRs de testes de aceitação do QA no agentsim-demo (xfail strict com raises=AssertionError, decode, visibilidade, guarda, memória do QA)
metadata:
  type: project
---

- **Pré-condição dentro do `xfail(raises=AssertionError)`:** um `assert status == 200` (ou outro assert de preparação) antes do assert do item faz um erro de configuração (303 para `/login`, 403 por `Host`, 404) sair como `xfail`. Peça `raise_for_status()`/`pytest.fail` e confira por leitura que cada página chega ao assert do item.
- **Decode forçado (`content.decode("utf-8")`)** esconde uma página sem charset (ex.: `/auth/callback`, `server.py`, `text/html` sem charset). Peça o decode pelo charset declarado.
- **"Texto visível" só por texto:** um parser de HTML que não recusa `hidden`, estilo inline, `aria-hidden`, `<template>` ou `<noscript>` aprova um rodapé escondido.
- **Item que já passa antes da tarefa** (guarda) entra sem `xfail`: é aceitável quando declarado no PR, mas a 7.4 ainda não tem essa categoria (pedir ao arquiteto).
- **Memória do QA no PR:** costuma trazer procedimento obsoleto (o modo de rodar "antes da F0.2"). Vários PRs do QA criam os mesmos arquivos de memória, o que gera conflito add/add. Peça que alinhem a versão.

**Why:** visto no PR #32 (M3.5); os mesmos riscos se repetem em toda aceitação por HTTP.
**How to apply:** em todo PR `[testes <ID>]`, procure esses cinco pontos antes de liberar.
