# agentsim-demo — descrição do projeto

## 2026-12-08 — pedido no chat (pelo usuário)

"vai, crie, arrume tudo, modo autonomo": montar a gestão do projeto (plano, modo autônomo, fluxo do time) sobre este repositório.

## Ponto de partida (produto existente)

O repositório é um fork do **WABIX AgentSim** (Felippe Ferrão, out/2026): aplicação web em Python 3.12 (servidor próprio, CrewAI, SQLite, front estático) que ensina a orquestração de agentes de IA a quem não é técnico. Hoje já tem:

- cadastro de agentes (6 passos: identidade, trabalho, modelo, ferramentas, skills, MCPs), times com gerente e importação/exportação;
- execução real com ChatGPT (OAuth próprio) ou API, conversa persistente e "Watch & run" ao vivo;
- ferramentas: pesquisa web, PDF, imagem, gráficos Plotly; skills em Markdown; MCP HTTP externo;
- demos: Comic Story Studio, Motor Coach (cotação de seguro com Brain) e o escritório animado da equipe.

Os requisitos originais estão em `KnowledgeBase/REQUIREMENTS.md` e o estado em `KnowledgeBase/STATUS.md`.

Pendências já declaradas pelo autor (STATUS, "Remaining work"): cancelamento de execução, retomada após reinício do servidor, cofre de credenciais cifrado, transporte MCP HTTP+SSE legado e OAuth de MCP remoto, vários perfis de credencial, hospedagem multiusuário.

## Lacunas

O pedido não diz o objetivo do cliente para este fork (demonstração, produto, base para outro sistema). As perguntas estão em `docs/plano.md` (P1 a P5).

## 2026-12-08 — descrição do cliente (o operador; repassada pelo Owl, enviada pelo usuário no chat)

Proposta aprovada pelo cliente em 2026-12-08.

**Objetivo:** este fork é uma **vitrine pública para entrevistas de emprego em Segurança de IA**. Mostra a capacidade de AI Ops do operador com DevSecOps, HITL, LangChain, LangGraph e o próprio fluxo do projectAgents (PA). **Não** é para fechar as pendências do autor original. O repositório já é público.

**Escopo do MVP:**
1. Cenário de uma **seguradora fictícia** em pt-BR, com nome inventado e dados sintéticos, sem marca real (nada de AXA).
2. O time do PA (PM, arquiteto, QA, dev e os revisores cego, cyber e adversarial) visível no Watch & run passando trabalho entre si, com os gates aparecendo.
3. **Gate HITL** com o `hitl-review-graph` (FabioLeitao/hitl-review-graph, LangGraph): antes de uma ação sensível do agente (emitir cotação, acessar a base), o humano aprova ou rejeita. Atenção: hoje ele descarta achados de modelo real por causa da linha exata; a correção está em andamento na hitl-review-graph#19. O agentsim-demo é o piloto da FabioLeitao/projectAgents#240.
4. **LangChain:** ferramentas e guardrails com escopo próprio por agente (excessive agency), com prompt injection, jailbreak e vazamento bloqueados ao vivo.
5. **DevSecOps:** SAST, varredura de dependências e de segredos e uma bateria de red teaming de IA rodando como Security Gate no CI.

Interface e docs em pt-BR, README também em inglês.

**Obrigatório pela licença do original:** manter a licença, o copyright e o rodapé visível "Created in 2026 by Felippe da Silva Ferrão - felippeferrao@wabix.net" e "Powered By Wabix"; o crédito do operador entra junto, sem esconder o do autor.

**Prioridade:** MVP apresentável primeiro (itens 1, 3, 4 e o gate do 5); o resto (item 2 e o restante do 5) depois.

**Respostas ao formulário r1 (pelo usuário, no chat, 2026-12-08):** P1 = demonstração local, com o código público no GitHub. P2 a P5 = fora do MVP, salvo se o desenho precisar.

## 2026-12-08 — aprovação do plano (pelo usuário, no chat)

O cliente aprovou o plano (visão de 2026-12-08) e as quatro suposições do formulário r2: P6 = "Seguradora Ipê"; P7 = o gate HITL não espera a hitl-review-graph#19; P8 = o red teaming no CI roda com modelo simulado; P9 = pedem aprovação emitir cotação e consultar a base de clientes. Palavras do operador: "Vai logo com isso!".

Restrição de repositório (feita pelo Owl, a pedido do operador): nada vai para o upstream `wabix` (push desativado). Issues, PRs e push só em FabioLeitao/agentsim-demo.
