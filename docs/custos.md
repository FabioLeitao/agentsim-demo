# Custos do projeto

Estimativas pelos preços da API, medidas com `custos.py` (skill `auditar-projeto`) no fim de cada rodada. Cada rodada também tem um evento `custo` na issue `[registro] Eventos do projeto` (#26). Num plano por assinatura, leia como proporção do limite de uso.

## Resumo

| Rodada | Início (UTC) | Total (US$) | Mesclado na rodada |
|---|---|---|---|
| 1 | 2026-12-08T17:30 | 65,46 | F0.2, F0.1, F0.3, testes M3.5/M3.2/M3.4, M3.2, M3.5 |
| **Acumulado** | | **65,46** | |

## Rodada 1, desde 2026-12-08T17:30

- **Total:** US$ 65,46.
- **Por agente:** arquiteto-senior 22,25 · revisor-senior 12,08 · revisor-cego 10,91 · project-manager 8,29 · backend-dev-senior 6,20 · qa-senior 3,10 · frontend-dev-senior 2,43 · sessão sem agente 0,14 · cyber-senior 0,06.
- **Por tarefa:** M3.5 13,39 · F0.2 12,89 · M3.2 8,57 · coordenação 8,29 · M3.4 5,85 · F0.1 5,20 · M3.3, F0.5, F0.6, F0.9, M3.6 1,51 cada · M3.1 1,37 · F0.8, F0.4 1,16 cada.
- **Entregas:** F0.2 (PR #33, exceção sem CI do operador), F0.1 (PR #38, CI), F0.3 (proteção do main), testes de aceitação M3.5 (#32), M3.2 (#35) e M3.4 (#37), M3.2 (PR #43), M3.5 (PR #45).
- **Chamou a atenção:** a F0.2 custou o dobro da média (desenho revisado por falha do `/tmp noexec`, 2 revisões); a cyber-senior quase não rodou (cano ocupado no host em 3 PRs); colisões no clone compartilhado entre agentes que trocam de branch.
