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

**Fim da rodada 1 (2026-12-08, US$ 65,46).** Mesclados: F0.1, F0.2, F0.3, M3.2, M3.5 e os testes de M3.2/M3.4/M3.5. Formulário r3 (docs/perguntas-cliente-r3-2026-12-08.pdf, P10–P17) enviado ao usuário em 2026-12-08.
**Próximos passos (rodada 2):**
- QA: testes da M3.3 (#7). Depois dev backend (M3.3 mista) e M3.4 (#8, já com testes; depende da M3.3).
- Backend: F0.5+F0.9 num PR (#27, #36); F0.8 (#30, risco alto → opus); F0.6 (#28); F0.10 (#39); M3.8 (#44).
- QA: F0.11 (#42). Frontend: M3.6 (#31), M3.9 (#46). Arquiteto: desenhar M3.7 (#40), F0.10, F0.11, M3.8, M3.9, M4.x, M5.x.
- Segurança não rodou nos SHAs 97eb138 (#43) e b693213 (#45): cano ocupado.
- PRs de memória do revisor #34 e #41 conflitam entre si: mesclar um, atualizar o outro.
- Decisão pendente do operador: ferramenta de teste de tela no navegador + axe-core (sugestão 8 do PR #45).
- Regra: o revisor-cego e o ci_local também trocam o clone; em paralelo só agentes que não trocam o commit do clone.
