# Plano — agentsim-demo

## Resumo

O `agentsim-demo` é um fork do WABIX AgentSim, um produto que já funciona (78 testes passando, segundo o STATUS de out/2026) e não tem gestão de projeto, CI nem issues. Este plano faz três coisas:

1. **F0 — Fundação:** põe o repositório no fluxo do time: CI no GitHub Actions rodando os testes e o lint, ambiente Docker de testes, proteção do `main` e a linha de base registrada.
2. **M1 — Robustez da execução:** fecha as pendências do próprio autor que mais afetam quem usa a demonstração: cancelar uma execução, não perder a execução quando o servidor reinicia e cifrar as credenciais guardadas.
3. **M2 — Integrações MCP:** o transporte HTTP+SSE legado e o OAuth de MCP remoto *(depende de P3)*.

A hospedagem multiusuário e os vários perfis de credencial ficam fora até o cliente dizer o objetivo (P1, P4). A suposição geral é que o fork é uma **demonstração local, para um usuário só**, como o original.

## Requisitos

| ID | Requisito | Módulo |
|---|---|---|
| R1 | Todo PR roda os testes (`pytest`) e o lint (`ruff`) no CI, e o `main` fica protegido | F0 |
| R2 | Os testes rodam num contêiner Docker isolado, sem credencial real | F0 |
| R3 | O comportamento atual (testes existentes) não regride | F0 |
| R4 | O usuário cancela uma execução em andamento, e ela fica salva como "cancelada" | M1 |
| R5 | Ao reiniciar, o servidor marca as execuções interrompidas e o usuário pode repeti-las com um clique | M1 *(depende de P2)* |
| R6 | As credenciais guardadas (tokens OAuth, chaves de API, segredos de MCP) ficam cifradas no disco | M1 *(depende de P5)* |
| R7 | Conexão MCP pelo transporte HTTP+SSE legado | M2 *(depende de P3)* |
| R8 | Conexão MCP remota com OAuth | M2 *(depende de P3)* |
| R9 (NF) | Nada do código ou das credenciais privadas do Cortex/Codex é reaproveitado (regra do original) | todos |
| R10 (NF) | Sem implantação pública | todos *(depende de P1)* |

## Timeline

### F0 — Fundação
- **F0.1** Workflow do GitHub Actions: `pytest` e `ruff` em Python 3.12, a partir do `requirements.lock` (R1, R3) — backend
- **F0.2** Compose de testes, com variáveis falsas de provedor (R2) — backend
- **F0.3** Proteção do `main` com o check da F0.1 (R1) — gestão
- **F0.4** Registro da linha de base: testes, cobertura e o que exige conta real (R3) — qa

### M1 — Robustez da execução (depois da F0)
- **M1.1** Cancelamento de execução: endpoint, estado `cancelada`, interrupção do CrewAI e botão "Parar" no Watch & run e no chat (R4) — backend + ux
- **M1.2** Retomada após reinício: marca as interrompidas e oferece "Repetir" (R5) — backend + ux *(depende de P2)*
- **M1.3** Cofre de credenciais cifrado, com migração dos arquivos atuais (R6) — backend *(depende de P5)*

### M2 — Integrações MCP (depois de M1) *(depende de P3)*
- **M2.1** Transporte MCP HTTP+SSE legado, com a configuração na página MCP Connections (R7) — backend + ux
- **M2.2** OAuth para MCP remoto, com a configuração na página MCP Connections (R8) — backend + ux

## Testes

### F0
- **T0.1** Um PR com um teste quebrado deixa o CI vermelho e o merge bloqueado (R1)
- **T0.2** A suíte inteira passa no contêiner, sem rede de provedor nem credencial (R2, R3)
- **T0.3** O número de testes do `main` não cai em relação à linha de base (R3)

### M1
- **T1.1** Cancelar uma execução de time em andamento: ela para em até 10 s e aparece como "cancelada" no histórico (R4)
- **T1.2** Cancelar uma execução já concluída devolve erro claro e nada muda (R4)
- **T1.3** Reiniciar o servidor no meio de uma execução: ela aparece como "interrompida", sem resposta duplicada (R5)
- **T1.4** "Repetir" uma execução interrompida cria uma execução nova com a mesma mensagem (R5) *(depende de P2)*
- **T1.5** Nenhum arquivo de credencial contém o token em texto claro (R6) *(depende de P5)*
- **T1.6** Uma instalação antiga migra as credenciais e continua conectada (R6) *(depende de P5)*

### M2
- **T2.1** Conectar a um servidor MCP HTTP+SSE de teste, descobrir e chamar uma ferramenta (R7)
- **T2.2** Conectar a um MCP remoto com OAuth de teste; um token inválido dá erro claro (R8)

## Perguntas ao cliente

### Respondidas
_(nenhuma)_

### Em aberto

- **P1 (prioritária):** Para que serve este fork? Por exemplo: você vai mostrar o AgentSim numa reunião, no seu notebook, ou quer que outras pessoas o usem por um endereço na internet? (a) demonstração local, para um usuário: o plano fica como está; (b) produto hospedado para várias pessoas: entram login de usuários, separação dos dados e implantação, o que mais que dobra o projeto; (c) base para outro sistema: o plano muda para o que esse sistema pedir. **Suposição:** (a), porque é o que o original faz e o que o nome "demo" indica. *Afeta:* R10, todo o escopo, M2.
- **P2:** Quando o servidor reinicia no meio de uma execução, o que deve acontecer? (a) marcar como interrompida e oferecer "Repetir" com um clique; (b) retomar sozinha de onde parou, o que custa bem mais, porque o CrewAI não guarda o estado no meio da execução; (c) só marcar como interrompida, que é quase o que já existe. **Suposição:** (a), o melhor custo para uma demonstração. *Afeta:* R5, M1.2, T1.3, T1.4.
- **P3:** Você precisa conectar servidores MCP antigos (HTTP+SSE) ou que exigem login (OAuth)? (a) sim, os dois; (b) só um deles; (c) não por ora: o M2 sai do plano. **Suposição:** (a), porque o autor original os listou como pendência. *Afeta:* M2 inteiro, R7, R8, T2.1, T2.2.
- **P4:** Vai precisar de mais de uma conta do ChatGPT ou de mais de uma chave de API ao mesmo tempo (por exemplo, uma pessoal e outra da empresa)? (a) não: fica uma conta por instalação, como hoje; (b) sim: entra uma tarefa nova de perfis de credencial. **Suposição:** (a). *Afeta:* escopo (nenhuma tarefa por ora).
- **P5:** A cifra das credenciais pode depender de uma senha digitada ao abrir o AgentSim, ou ele deve abrir sem senha? (a) chave guardada pelo sistema operacional (keyring), sem senha extra; (b) senha mestra a cada início. **Suposição:** (a), porque não muda o uso de quem já conhece o app. *Afeta:* R6, M1.3, T1.5, T1.6.
