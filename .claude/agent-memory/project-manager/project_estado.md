---
name: project-estado
description: Estado do agentsim-demo — vitrine de Segurança de IA; plano refeito em 2026-12-08, aprovado 2026-12-08, 25 issues publicadas, fluxo iniciado
metadata:
  type: project
---
O fork é uma **vitrine pública para entrevistas em Segurança de IA** (descrição do cliente, o próprio operador, em 2026-12-08, repassada pelo Owl). Ela não fecha as pendências do autor original: M1 e M2 ficaram riscados. MVP: F0 → M3 (seguradora fictícia) → M4 (gate HITL com o hitl-review-graph; piloto da projectAgents#240) + M5 (guardrails LangChain) → M6 (Security Gate no CI) → L1. Depois do MVP: M7 (o time do PA no Watch & run) e M8.

**Why:** o cliente quer mostrar AI Ops/DevSecOps/HITL/LangChain/LangGraph. A licença do original exige manter o rodapé do Felippe e o "Powered By Wabix" (R13).
**How to apply:** respondidas P1 (demonstração local, código público) e P2–P5 (fora do MVP). Em aberto, no formulário r2 (docs/perguntas-cliente-r2-2026-12-08.pdf, enviado em 2026-12-08): P6 (nome; suposição "Seguradora Ipê"), P7 (não esperar a hitl-review-graph#19), P8 (red team no CI com modelo simulado), P9 (aprovação humana para emitir cotação e consultar a base). A visão "Plano do projeto para aprovação" está em docs/visao-projeto-2026-12-08.pdf. Nenhuma issue até o cliente aprovar; depois, publicar-tarefas e coordenar-fluxo, começando por F0.1 e M3.1. A palavra "AXA" só aparece no KnowledgeBase/STATUS.md (resolvida na M3.4). Lembrar o r2 no início de cada sessão.

**Execução (2026-12-08):** cliente aprovou o plano e P6–P9 pelas suposições. Issues #1–#25 (tarefas) e #26 ([registro]). Última sincronização: 2026-12-08. Rodada 1 iniciada 2026-12-08T17:30 UTC: base entregue (M3.1 fechada); F0.2 liberada ao backend; QA nos testes da M3.5; F0.5–F0.8 e M3.6 criadas (#27–#31); F0.8 adiada à espera do operador (ADR-013, CrewAI 1.15.50); P10–P12 novas → formulário r3 no fim da rodada. Remoto `wabix` sem push (proteção do Owl; não alterar); tudo só em FabioLeitao/agentsim-demo.

**Rodada 1 (até 2026-12-08 ~20h UTC):** mesclados F0.2 (PR #33, exceção sem CI) e F0.1 (PR #38); proteção do main aplicada (testes). Criadas F0.9 #36, F0.10 #39, M3.7 #40. PRs de testes do QA abertos: #32 (M3.5, conflito no conftest), #35 (M3.2), #37 (M3.4, precisa ajuste ao desenho revisado da M3.4). PR #34 = memória do revisor. Perguntas novas P10–P17 → formulário r3 no fim da rodada. O `main` local rastreia `wabix/main`: atualizar sempre com `git rebase origin/main`, nunca `git pull`.

**Rodada 1 em andamento (início 2026-12-08T17:30 UTC). Próximos passos:**
- M3.2, PR #43 (head 97eb138): cyber → cego → revisor-senior → merge.
- M3.4 testes, PR #37: volta ao QA (haiku) por conflito add/add na memória do qa-senior (lado do PR; tirar linhas 13 e 16; check-all de novo); depois cego novo + senior.
- M3.5 (#9): liberar ao frontend-dev (sonnet) depois da M3.2 (não pôr dois que trocam branch juntos).
- Depois: QA testes M3.3 (#7); F0.5+F0.9 num PR (backend); F0.8, F0.6, F0.4, F0.10, F0.11 (#42, qa), M3.6, M3.7 (#40).
- PRs de memória #34 e #41 (revisor) esperam revisão.
- Fim da rodada: custo (custos.py desde 2026-12-08T17:30), docs/custos.md, formulário r3 com P10–P17.
