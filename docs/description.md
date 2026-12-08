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
