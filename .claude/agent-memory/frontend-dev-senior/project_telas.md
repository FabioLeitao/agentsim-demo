---
name: project-telas
description: Padrões de tela do agentsim-demo que não estão óbvios no código (rodapé da licença, páginas fora de static/, ferramentas de teste de tela)
metadata:
  type: project
---

- **Rodapé da licença (M3.5, ADR-008):** as quatro páginas (`/`, `/login`, `/auth/callback`, `/architecture.html`) têm o rodapé com as três linhas. O texto está literal em quatro lugares (`static/index.html`, `site_access.LOGIN_HTML`, `server.py` no ramo `/auth/callback`, `scripts/add-footer.py`) porque o desenho manda assim; `tests/test_atribuicao.py` confere cada um.
  **Why:** obrigação da licença num repositório público; o desenho prevê mudar a linha 3 nas quatro páginas se o cliente mudar o crédito (pergunta P12).
  **How to apply:** página HTML nova em `static/` precisa do rodapé e de entrar em `PAGINAS_CONFERIDAS` do teste (D3.5-6).
- **Mapa da arquitetura:** `static/architecture.html` nunca é editado à mão; só o `scripts/add-footer.py` mexe nele, e o `architecture/verification.json` guarda o SHA-256 do HTML pós-processado.
- **Sem Playwright nem axe-core na stack** (arquitetura, seção 8); o contêiner de testes roda sem rede. A conferência de acessibilidade é manual e vai declarada no PR. O contêiner tem `chromium` (`BROWSER_PATH`).
- **Base visual (M3.6)** ainda não estava no `main` em 2026-12-08: `style.css` sem variáveis; não introduzir hex novo enquanto isso.
- **`ruff format`:** os módulos herdados (`server.py`, `site_access.py`) não estão formatados; o portão só roda `ruff check`. Formate só arquivos novos.
