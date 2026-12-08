#!/usr/bin/env python3
"""Insere o rodapé de atribuição (licença do AgentSim) num HTML gerado (M3.5, ADR-008).

Uso: scripts/add-footer.py <arquivo.html>

Põe o bloco imediatamente antes do último </body>. É idempotente: se o arquivo já
tem o bloco (data-attribution="agentsim-license"), não muda nada. Sem </body>, sai
com 1 e não altera o arquivo. O arquivo é lido e gravado em bytes, para não mexer
em fins de linha nem no resto do conteúdo.
"""

import sys
from pathlib import Path

MARCA = b'data-attribution="agentsim-license"'

# O mesmo texto do rodapé do login e do /auth/callback; o teste tests/test_atribuicao.py
# confere as três linhas em cada página.
RODAPE = (
    '<footer data-attribution="agentsim-license" style="display:flex;flex-wrap:wrap;'
    "justify-content:center;gap:4px 24px;width:100%;box-sizing:border-box;margin-top:24px;"
    "padding:12px 24px;border-top:1px solid #e5eaf2;background:#fff;color:#657493;"
    'font:12px/1.5 system-ui,sans-serif;text-align:center">'
    "<span>Created in 2026 by Felippe da Silva Ferrão - "
    '<a href="mailto:felippeferrao@wabix.net" style="color:inherit">felippeferrao@wabix.net</a>'
    "</span> "
    '<strong style="color:#152653">Powered By Wabix</strong> '
    '<span lang="pt-BR">Versão modificada por Fabio Tavares Leitao (2026) — '
    "fork independente, sem vínculo com a Wabix</span>"
    "</footer>\n"
).encode("utf-8")


def main(argv):
    if len(argv) != 1:
        print("uso: scripts/add-footer.py <arquivo.html>", file=sys.stderr)
        return 2
    arquivo = Path(argv[0])
    conteudo = arquivo.read_bytes()
    if MARCA in conteudo:
        return 0
    fim = conteudo.rfind(b"</body>")
    if fim < 0:
        print(f"add-footer: {arquivo} não tem </body>", file=sys.stderr)
        return 1
    arquivo.write_bytes(conteudo[:fim] + RODAPE + conteudo[fim:])
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
