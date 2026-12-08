---
name: project-estado
description: Estado do agentsim-demo — vitrine de Segurança de IA; plano refeito em 2026-12-08, aguardando aprovação; formulário r2 (P6–P9) enviado
metadata:
  type: project
---
O fork é uma **vitrine pública para entrevistas em Segurança de IA** (descrição do cliente, o próprio operador, em 2026-12-08, repassada pelo Owl). Ela não fecha as pendências do autor original: M1 e M2 ficaram riscados. MVP: F0 → M3 (seguradora fictícia) → M4 (gate HITL com o hitl-review-graph; piloto da projectAgents#240) + M5 (guardrails LangChain) → M6 (Security Gate no CI) → L1. Depois do MVP: M7 (o time do PA no Watch & run) e M8.

**Why:** o cliente quer mostrar AI Ops/DevSecOps/HITL/LangChain/LangGraph. A licença do original exige manter o rodapé do Felippe e o "Powered By Wabix" (R13).
**How to apply:** respondidas P1 (demonstração local, código público) e P2–P5 (fora do MVP). Em aberto, no formulário r2 (docs/perguntas-cliente-r2-2026-12-08.pdf, enviado em 2026-12-08): P6 (nome; suposição "Seguradora Ipê"), P7 (não esperar a hitl-review-graph#19), P8 (red team no CI com modelo simulado), P9 (aprovação humana para emitir cotação e consultar a base). A visão "Plano do projeto para aprovação" está em docs/visao-projeto-2026-12-08.pdf. Nenhuma issue até o cliente aprovar; depois, publicar-tarefas e coordenar-fluxo, começando por F0.1 e M3.1. A palavra "AXA" só aparece no KnowledgeBase/STATUS.md (resolvida na M3.4). Lembrar o r2 no início de cada sessão.
