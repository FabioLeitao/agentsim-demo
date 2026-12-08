---
name: feedback-clone-paralelo
description: Não rodar em paralelo dois agentes que trocam de branch no mesmo clone (dev + QA)
metadata:
  type: feedback
---
Nunca ponha em paralelo dois agentes que criam branch e commitam no mesmo clone (ex.: backend-dev e qa-senior). Em paralelo, só um que escreve no clone com um que só lê (cyber, revisor) ou que grava direto no main sem trocar o branch de outro.

**Why:** em 2026-12-08 o QA trocou o clone para o branch dele no meio da F0.2; o commit do dev caiu no branch do QA, o dev reapontou o próprio branch com `branch -f` e um branch remoto ficou contaminado (testes/M3.5-atribuicao).
**How to apply:** ao escolher a segunda vaga, cheque se os dois agentes escrevem em branches; se sim, serialize.
