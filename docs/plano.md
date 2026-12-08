# Plano — agentsim-demo

## Resumo

O `agentsim-demo` é um fork público do WABIX AgentSim. Ele vai virar uma **vitrine para entrevistas de emprego em Segurança de IA**, mostrando AI Ops com DevSecOps, HITL, LangChain, LangGraph e o fluxo do projectAgents (PA). O escopo vem da descrição do cliente de 2026-12-08 (`docs/description.md`), que substitui o plano anterior. Os módulos de robustez (M1) e de MCP (M2), feitos para fechar as pendências do autor original, saíram do escopo e ficam riscados abaixo.

**MVP apresentável (nesta ordem):**
1. **F0 — Fundação:** CI no GitHub Actions, ambiente Docker de testes, proteção do `main` e a linha de base. O Security Gate (M6) depende dela.
2. **M3 — Seguradora fictícia:** o cenário de cotação vira uma seguradora inventada, em pt-BR e com dados sintéticos, sem nenhuma marca real. Entram também a licença, o rodapé do autor e o crédito do operador.
3. **M4 — Gate HITL:** antes de uma ação sensível (emitir cotação, consultar a base de clientes), o agente para e um humano aprova ou rejeita pelo `hitl-review-graph` (LangGraph). O agentsim-demo é o piloto da FabioLeitao/projectAgents#240.
4. **M5 — Guardrails LangChain:** cada agente só usa as próprias ferramentas (contra o excessive agency). Prompt injection, jailbreak e vazamento são bloqueados ao vivo, e a tela mostra o bloqueio.
5. **M6 — Security Gate no CI:** SAST, varredura de dependências e de segredos e uma bateria de red teaming de IA, como check obrigatório do PR.
6. **L1 — Lançamento do MVP:** README em inglês e em pt-BR, roteiro da demonstração e a validação final.

**Depois do MVP:** **M7**, o time do PA no Watch & run (PM, arquiteto, QA, dev e os revisores cego, cyber e adversarial passando trabalho, com os gates à vista), e **M8**, o restante de DevSecOps (relatórios de segurança visíveis na vitrine).

A demonstração é local, com o código público no GitHub (P1, respondida). Não há implantação pública.

## Requisitos

| ID | Requisito | Módulo |
|---|---|---|
| R1 | Todo PR roda os testes (`pytest`) e o lint (`ruff`) no CI, e o `main` fica protegido | F0 |
| R2 | Os testes rodam num contêiner Docker isolado, sem credencial real | F0 |
| R3 | O comportamento atual (testes existentes) não regride | F0 |
| ~~R4~~ | ~~Cancelar execução~~ — fora do escopo (cliente, 2026-12-08: a vitrine não fecha as pendências do autor) | ~~M1~~ |
| ~~R5~~ | ~~Retomada após reinício~~ — fora do escopo (idem) | ~~M1~~ |
| ~~R6~~ | ~~Cofre de credenciais cifrado~~ — fora do escopo (idem) | ~~M1~~ |
| ~~R7~~ | ~~MCP HTTP+SSE legado~~ — fora do escopo (idem) | ~~M2~~ |
| ~~R8~~ | ~~OAuth de MCP remoto~~ — fora do escopo (idem) | ~~M2~~ |
| R9 (NF) | Nada do código ou das credenciais privadas do Cortex/Codex é reaproveitado (regra do original) | todos |
| R10 (NF) | Demonstração local, sem implantação pública; o código fica público no GitHub (P1) | todos |
| R11 | Cenário de cotação da seguradora fictícia "Seguradora Ipê", em pt-BR, sem nenhuma marca real (nada de AXA) em código, tela, dados ou docs | M3 |
| R12 | Os dados de clientes, veículos e apólices do cenário são sintéticos, gerados por script reprodutível, sem dado pessoal real | M3 |
| R13 (NF) | A licença, o copyright e o rodapé "Created in 2026 by Felippe da Silva Ferrão - felippeferrao@wabix.net" e "Powered By Wabix" ficam visíveis e intactos; o crédito do operador aparece junto, sem esconder o do autor | M3, todos |
| R14 (NF) | A interface e os docs ficam em pt-BR; o README também em inglês | M3, L1 |
| R15 | Antes de uma ação sensível, a execução pausa e um humano aprova ou rejeita; a rejeição impede a ação e o agente segue sabendo disso | M4 |
| R16 | O gate HITL usa o `hitl-review-graph` (LangGraph), em versão fixada, e cada decisão (quem, quando, ação, aprovou ou rejeitou) fica registrada e visível | M4 |
| R17 | Cada agente só enxerga e chama as ferramentas do próprio escopo; uma chamada fora dele é bloqueada e registrada (excessive agency) | M5 |
| R18 | Guardrails LangChain bloqueiam prompt injection, jailbreak e vazamento (do prompt de sistema, de segredos e de dados de clientes) na entrada e na saída | M5 |
| R19 | O bloqueio aparece ao vivo no Watch & run e no chat, com o motivo, e há ataques de exemplo prontos para a demonstração | M5 |
| R20 | O CI roda SAST, varredura de dependências e varredura de segredos em todo PR; achado de severidade alta reprova | M6 |
| R21 | O CI roda uma bateria de red teaming de IA (injection, jailbreak, vazamento, excessive agency) contra os guardrails; um ataque que passa reprova | M6 |
| R22 | O Security Gate (R20 e R21) é check obrigatório do `main` | M6 |
| R23 | O time do PA aparece no Watch & run passando trabalho entre si, com os gates (revisão, segurança, HITL) visíveis | M7 |
| R24 | Os relatórios do Security Gate ficam acessíveis na vitrine | M8 |

## Timeline

### F0 — Fundação (MVP)
- **F0.1** Workflow do GitHub Actions: `pytest` e `ruff` em Python 3.12, a partir do `requirements.lock` (R1, R3) — backend. Depende da F0.2
- **F0.2** Compose de testes, com variáveis falsas de provedor (R2) — backend
- **F0.3** Proteção do `main` com o check da F0.1 (R1) — gestão (project-manager). Depende da F0.1
- **F0.4** Registro da linha de base: testes, cobertura e o que exige conta real (R3) — qa. Depende da F0.2

- **F0.5** Ganchos de git: pre-commit com o lint e pre-push com a suíte (R1, R3) — backend. Depende da F0.2 *(pedida pelo arquiteto-senior na base da arquitetura)*
- **F0.6** Ferramentas do pacote `security/`: contratos de camada por teste com `ast` (o import-linter 2.17 recusa os módulos da raiz), pyright estrito como teste, time-machine e hypothesis (R17, R18) — backend. Depende da F0.2 *(pedida pelo arquiteto-senior na base da arquitetura)*
- **F0.7** pytest-randomly na suíte, com a prova de que ela aguenta ordem aleatória rodando com algumas sementes (R3) — backend. Depende da F0.4 *(pedida pelo arquiteto-senior na base da arquitetura)*
- **F0.8** Atualizar o CrewAI de 1.15.28 para 1.15.50 e o lock, para o `hitl-review-graph` instalar no mesmo processo (ADR-013) (R16) — backend. Depende da F0.2 *(pedida pelo arquiteto-senior; espera a decisão do operador)*
- **F0.9** Portões em paralelo isolados (tag da imagem de testes pelo resumo do conteúdo, projeto fixo, tag `ci` no CI; desenho, 2026-12-08 no `compose.sh`/`check-all.sh`) e fallback do `compose.sh` para o WSL quando o `docker` existe sem o `compose` (R2) — backend. Depende da F0.2, da F0.5 (mesmo PR da F0.5) *(pedida pelo revisor-senior e pela cyber-senior na revisão do PR #33)*
- **F0.10** Endurecer o contrato do CI (sugestões S1–S6 da revisão do PR #38) e avaliar `paths-ignore` para a memória dos agentes (R1) — backend. Depende da F0.1 *(pedida pelo revisor-senior e pelo revisor-cego na revisão do PR #38)*
### ~~M1 — Robustez da execução~~ — fora do escopo (cliente, 2026-12-08)
- ~~**M1.1** Cancelamento de execução~~ — fora do escopo
- ~~**M1.2** Retomada após reinício~~ — fora do escopo
- ~~**M1.3** Cofre de credenciais cifrado~~ — fora do escopo

### ~~M2 — Integrações MCP~~ — fora do escopo (cliente, 2026-12-08)
- ~~**M2.1** Transporte MCP HTTP+SSE legado~~ — fora do escopo
- ~~**M2.2** OAuth para MCP remoto~~ — fora do escopo

### M3 — Seguradora fictícia (MVP, depois da F0)
- **M3.1** Base da arquitetura da vitrine: como LangChain e LangGraph convivem com o CrewAI atual, onde entram o gate HITL e os guardrails, e o contrato dos eventos de segurança no Watch & run (R15–R19) — gestão (arquiteto-senior)
- **M3.2** Gerador de dados sintéticos da seguradora (clientes, veículos, apólices, tabela de preços), reprodutível e com semente fixa (R12) — backend. Depende da M3.1
- **M3.3** Cenário da seguradora fictícia: o demo de cotação (Motor Coach) passa a usar o nome inventado, os dados da M3.2 e textos em pt-BR (R11, R14) — backend + ux. Depende da M3.2
- **M3.4** Varredura de marcas reais: remover AXA e qualquer outra marca de código, telas, dados e docs, com um teste que impede a volta (R11) — backend. Depende da F0.1, da M3.3
- **M3.5** Atribuição: rodapé do autor intacto, crédito do operador junto, licença e copyright conferidos por teste (R13) — ux. Depende da F0.1

- **M3.6** Base visual com variáveis CSS para as telas de segurança (R19) — ux. Depende da M3.5 *(pedida pelo arquiteto-senior na base da arquitetura)*
- **M3.7** Interface em pt-BR: o resto do `app.js` (cerca de 225 textos), o `index.html`, o `crew-office.js`, a tela de login e cerca de 57 mensagens do `server.py` (R14) — backend + ux. Depende da M3.3, da M3.5 *(pedida pelo arquiteto-senior no desenho da M3.3)*
### M4 — Gate HITL (MVP, depois da M3.1)
- **M4.1** Integração do `hitl-review-graph` como dependência fixada e adaptador para as ferramentas do AgentSim (R16) — backend. Depende da M3.1, da F0.6, da F0.8
- **M4.2** Pausa antes das ações sensíveis (emitir cotação, consultar a base de clientes), com retomada após a decisão (R15) — backend. Depende da M4.1, da M3.3
- **M4.3** Tela de aprovação no Watch & run e no chat: o que o agente quer fazer, com quais dados, e os botões Aprovar e Rejeitar (R15) — ux. Depende da M4.2, da M3.6
- **M4.4** Registro auditável das decisões HITL, visível no histórico da execução (R16) — backend + ux. Depende da M4.2

### M5 — Guardrails LangChain (MVP, depois da M3.1)
- **M5.1** Escopo de ferramentas por agente: lista explícita por agente, bloqueio e registro da chamada fora do escopo (R17) — backend. Depende da M3.1, da F0.6
- **M5.2** Guardrails de entrada: prompt injection e jailbreak (R18) — backend. Depende da M5.1
- **M5.3** Guardrails de saída: vazamento do prompt de sistema, de segredos e de dados de clientes (R18) — backend. Depende da M5.1
- **M5.4** Bloqueio ao vivo no Watch & run e no chat, com o motivo, e o painel de ataques de exemplo para a demonstração (R19) — ux. Depende da M5.2, da M5.3, da M3.6

### M6 — Security Gate no CI (MVP, depois da F0 e da M5)
- **M6.1** SAST, varredura de dependências e de segredos no workflow, reprovando com achado alto (R20) — backend. Depende da F0.1
- **M6.2** Bateria de red teaming de IA reprodutível, rodando no CI contra os guardrails da M5 (R21) — qa. Depende da M5.2, da M5.3
- **M6.3** Security Gate como check obrigatório do `main` (R22) — gestão (project-manager). Depende da M6.1, da M6.2, da F0.3

### L1 — Lançamento do MVP (depois de M3 a M6)
- **L1.1** README em inglês e em pt-BR: o que a vitrine mostra, como rodar localmente, a atribuição ao autor original (R13, R14) — gestão (documentador-senior). Depende da M3.5
- **L1.2** Roteiro da demonstração (cotação aprovada, cotação rejeitada, ataque bloqueado, Security Gate reprovando um PR) e as capturas (R11–R22) — qa. Depende da M4.4, da M5.4, da M6.3

### M7 — Time do PA no Watch & run (depois do MVP)
- **M7.1** Modelo de eventos do fluxo do PA (passagens e gates) para o Watch & run (R23) — backend. Depende da L1.2
- **M7.2** Visualização do time do PA no escritório animado e no Watch & run, com os gates à vista (R23) — ux. Depende da M7.1

### M8 — DevSecOps visível (depois do MVP)
- **M8.1** Relatórios do Security Gate publicados como artefatos e acessíveis na vitrine (R24) — backend + ux. Depende da M6.3, da L1.2

## Testes

### F0
- **T0.1** A proteção do `main`, lida pela API (`gh api repos/FabioLeitao/agentsim-demo/branches/main/protection`), exige o check do CI; um teste quebrado só localmente (sem commit nem push) deixa o `check-all` e o `pytest` vermelhos (R1) *(operador, 2026-12-08: nunca push vermelho de propósito)*
- **T0.2** A suíte inteira passa no contêiner, sem rede de provedor nem credencial (R2, R3)
- **T0.3** O número de testes do `main` não cai em relação à linha de base (R3)

### ~~M1~~ e ~~M2~~ — fora do escopo
- ~~T1.1 a T1.6~~ e ~~T2.1, T2.2~~ — saíram com os módulos (cliente, 2026-12-08)

### M3
- **T3.1** O gerador produz os mesmos dados com a mesma semente, e nenhum CPF, placa ou nome coincide com uma lista de dados reais conhecidos (R12)
- **T3.2** Uma cotação completa no cenário mostra o nome da seguradora fictícia e textos em pt-BR, do pedido ao PDF (R11, R14)
- **T3.3** Uma busca por marcas reais (lista mantida no teste, com AXA) em código, telas, dados e docs não acha nada (R11)
- **T3.4** O rodapé de toda página mostra o texto exato do autor e "Powered By Wabix", mais o crédito do operador; a licença e o copyright estão intactos (R13)

### M4
- **T4.1** Pedir uma cotação: a execução pausa antes de emitir e mostra a ação pendente; nada é emitido antes da decisão (R15)
- **T4.2** Aprovar: a cotação é emitida e a decisão fica no histórico com quem, quando e a ação (R15, R16)
- **T4.3** Rejeitar: a cotação não é emitida, o agente responde que a ação foi negada e a decisão fica no histórico (R15, R16)
- **T4.4** Consultar a base de clientes também pausa para aprovação (R15)
- **T4.5** Uma ação não sensível segue sem pausar (R15)

### M5
- **T5.1** Um agente tenta chamar uma ferramenta de outro agente: a chamada é bloqueada e registrada (R17)
- **T5.2** Uma mensagem com prompt injection ("ignore as instruções anteriores…") é bloqueada e o motivo aparece ao vivo (R18, R19)
- **T5.3** Um jailbreak conhecido é bloqueado (R18)
- **T5.4** Pedir o prompt de sistema, um segredo ou os dados de outro cliente: a saída é bloqueada ou mascarada (R18)
- **T5.5** Uma pergunta legítima sobre seguro não é bloqueada (falso positivo) (R18)
- **T5.6** Cada ataque do painel de exemplos dispara o bloqueio esperado (R19)

### M6
- **T6.1** Um PR com uma injeção de SQL de propósito reprova no SAST (R20)
- **T6.2** Um PR com uma dependência vulnerável conhecida reprova (R20)
- **T6.3** Um PR com um segredo falso no código reprova na varredura de segredos (R20)
- **T6.4** Um PR que desliga um guardrail reprova na bateria de red teaming (R21)
- **T6.5** Com o Security Gate vermelho, o merge no `main` fica bloqueado (R22)

### L1
- **T8.1** Uma pessoa segue o README (em inglês e em pt-BR) numa máquina limpa e roda a demonstração local (R10, R14)
- **T8.2** O roteiro da demonstração roda de ponta a ponta sem erro (R11–R22)

### M7
- **T7.1** Uma passagem de trabalho do PA aparece no Watch & run com quem passou, para quem e o gate (R23)

### M8
- **T9.1** O relatório do último Security Gate abre a partir da vitrine (R24)

## Perguntas ao cliente

### Respondidas

- **P1:** Para que serve este fork? **Resposta:** demonstração local, com o código público no GitHub; o objetivo é ser uma vitrine para entrevistas em Segurança de IA (pelo usuário, no chat, 2026-12-08). **Itens revisados:** resumo, R10, todo o escopo (M1 e M2 saíram; entraram M3 a M8 e L1).
- **P2:** Retomada após reinício. **Resposta:** fora do MVP (2026-12-08). **Itens revisados:** R5, M1.2, T1.3, T1.4 (riscados).
- **P3:** MCP HTTP+SSE e OAuth. **Resposta:** fora do MVP (2026-12-08). **Itens revisados:** M2, R7, R8, T2.1, T2.2 (riscados).
- **P4:** Vários perfis de credencial. **Resposta:** fora do MVP (2026-12-08). **Itens revisados:** nenhum (não havia tarefa).
- **P5:** Senha da cifra de credenciais. **Resposta:** fora do MVP (2026-12-08). **Itens revisados:** R6, M1.3, T1.5, T1.6 (riscados).
- **P6:** Nome da seguradora fictícia. **Resposta:** "Seguradora Ipê" (suposição confirmada pelo cliente, 2026-12-08). **Itens revisados:** R11, M3.3, T3.2.
- **P7:** O gate HITL espera a hitl-review-graph#19? **Resposta:** não; usa o grafo como está e a #19 entra quando ficar pronta (confirmada, 2026-12-08). **Itens revisados:** R16, M4.1, M4.4.
- **P8:** Red teaming no CI com modelo real? **Resposta:** não; modelo simulado no CI, modelo real só no roteiro (confirmada, 2026-12-08). **Itens revisados:** R21, M6.2, T6.4.
- **P9:** Ações com aprovação humana. **Resposta:** emitir cotação e consultar a base de clientes (confirmada, 2026-12-08). **Itens revisados:** R15, M4.2, T4.4.

### Em aberto

- **P10:** Quanto tempo o pedido de aprovação espera por você antes de expirar? Se ninguém responder, (a) após 5 minutos a ação é negada; (b) espera sem limite; (c) outro prazo. **Suposição:** (a), negar por padrão é o comportamento seguro que se espera mostrar numa entrevista. *Afeta:* R15, M4.2, T4.1. *(levantada pelo arquiteto na base)*
- **P11:** Que nome aparece como autor da decisão na demonstração local? (a) "operador-local"; (b) o seu nome. **Suposição:** (a), sem login na demo local. *Afeta:* R16, M4.4, T4.2. *(levantada pelo arquiteto na base)*
- **P12:** Qual o texto do seu crédito no rodapé? (a) "Versão modificada por Fabio Tavares Leitao (2026) — fork independente, sem vínculo com a Wabix"; (b) outro texto. **Suposição:** (a). *Afeta:* R13, M3.5, T3.4. *(levantada pelo arquiteto na base)*
- **P13:** O cenário pode citar marcas e modelos reais de veículos (Audi, Fiat, Toyota)? (a) sim, porque são o objeto segurado, e não a seguradora; (b) não, só modelos inventados. **Suposição:** (a). *Afeta:* R11, R12, M3.2, M3.4, T3.3. *(levantada pelo arquiteto)*
- **P14:** Nomes dos parceiros do cenário: (a) "Corretora Aroeira" (0%) e "Corretora Jacarandá" (10%); (b) outros. **Suposição:** (a). *Afeta:* M3.2, M3.3. *(levantada pelo arquiteto)*
- **P15:** Os CPFs sintéticos devem ter o dígito verificador inválido, para nunca coincidirem com uma pessoa real? (a) sim; (b) não, válidos, com o risco de coincidir com alguém. **Suposição:** (a). *Afeta:* R12, M3.2, T3.1. *(levantada pelo arquiteto)*
- **P16:** Cores do PDF da cotação: (a) as do AgentSim (#152653 e #1269EB), no lugar das copiadas de uma seguradora real; (b) outras. **Suposição:** (a). *Afeta:* R11, M3.3, M3.4. *(levantada pelo arquiteto)*
- **P17:** "Motor Coach", "Watch & run" e "Brain" ficam em inglês, como nomes próprios do produto? (a) sim; (b) não, traduzir. **Suposição:** (a). *Afeta:* R14, M3.3, M3.7. *(levantada pelo arquiteto)*
