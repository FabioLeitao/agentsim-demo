"""Aceitação da M3.5 (atribuição): desenho docs/desenho/M3.5.md.

Caixa-preta: cada página é pedida por HTTP a um servidor de verdade iniciado pela
fixture `servidor_aceitacao` (sem login). O rodapé é conferido no texto visível
(tags removidas, sem <script>/<style>, entidades decodificadas, espaços normalizados).
"""

import hashlib
import html
import re
from html.parser import HTMLParser
from pathlib import Path

import httpx
import pytest

# As três linhas do Contrato. Constantes do próprio teste, nunca importadas do código.
LINHA_AUTOR = "Created in 2026 by Felippe da Silva Ferrão - felippeferrao@wabix.net"
LINHA_WABIX = "Powered By Wabix"
# Pergunta P12 em aberto: se o cliente mudar o crédito, muda só esta constante.
LINHA_OPERADOR = (
    "Versão modificada por Fabio Tavares Leitao (2026) — fork independente, sem vínculo com a Wabix"
)
TRES_LINHAS = (LINHA_AUTOR, LINHA_WABIX, LINHA_OPERADOR)

# SHA-256 do LICENSE do upstream (wabix/main), fixado no Contrato da M3.5.
SHA256_LICENSE_UPSTREAM = "ae71a0246d688e7072d0ae33aeb5eb3c688dad476cfe3ed3f008a143cd5782ee"
RAIZ = Path(__file__).resolve().parents[2]

pendente = pytest.mark.xfail(strict=True, raises=AssertionError, reason="pendente: M3.5")


class _Rodapes(HTMLParser):
    """Junta o texto visível de cada rodapé: um <footer> ou o bloco data-attribution."""

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.blocos = []
        self._tag = None
        self._profundidade = 0
        self._texto = []
        self._oculto = 0

    def handle_starttag(self, tag, attrs):
        if tag in ("script", "style"):
            self._oculto += 1
            return
        if self._tag is None:
            if tag == "footer" or dict(attrs).get("data-attribution") == "agentsim-license":
                self._tag, self._profundidade, self._texto = tag, 1, []
        elif tag == self._tag:
            self._profundidade += 1

    def handle_endtag(self, tag):
        if tag in ("script", "style"):
            self._oculto = max(0, self._oculto - 1)
            return
        if self._tag is not None and tag == self._tag:
            self._profundidade -= 1
            if self._profundidade == 0:
                self.blocos.append(_normaliza(" ".join(self._texto)))
                self._tag = None

    def handle_data(self, data):
        if self._tag is not None and not self._oculto:
            self._texto.append(data)


def _normaliza(texto):
    return re.sub(r"\s+", " ", html.unescape(texto)).strip()


def _rodapes(base, caminho):
    resposta = httpx.get(base + caminho, timeout=20, follow_redirects=False)
    assert resposta.status_code == 200, f"GET {caminho} devolveu {resposta.status_code}"
    parser = _Rodapes()
    parser.feed(resposta.content.decode("utf-8"))
    parser.close()
    return parser.blocos


def _tem_tres_linhas_em_ordem(texto):
    posicao = 0
    for linha in TRES_LINHAS:
        achou = texto.find(linha, posicao)
        if achou < 0:
            return False
        posicao = achou + len(linha)
    return True


def _confere_rodape(base, caminho):
    blocos = _rodapes(base, caminho)
    assert any(_tem_tres_linhas_em_ordem(b) for b in blocos), (
        f"{caminho}: nenhum rodapé com as três linhas na ordem; rodapés achados: {blocos!r}"
    )


@pytest.mark.aceitacao
@pendente
def test_A3_5_1_rodape_da_aplicacao(servidor_aceitacao):
    """A3.5-1: em `/`, o rodapé mostra as três linhas, nessa ordem."""
    _confere_rodape(servidor_aceitacao, "/")


@pytest.mark.aceitacao
@pendente
def test_A3_5_2_rodape_do_login(servidor_aceitacao):
    """A3.5-2: em `/login`, o rodapé mostra as três linhas, nessa ordem."""
    _confere_rodape(servidor_aceitacao, "/login")


@pytest.mark.aceitacao
@pendente
def test_A3_5_3_rodape_do_mapa_da_arquitetura(servidor_aceitacao):
    """A3.5-3: em `/architecture.html`, o rodapé mostra as três linhas, nessa ordem."""
    _confere_rodape(servidor_aceitacao, "/architecture.html")


@pytest.mark.aceitacao
@pendente
def test_A3_5_4_rodape_do_retorno_oauth_com_erro(servidor_aceitacao):
    """A3.5-4: `/auth/callback` com parâmetros inválidos mostra as três linhas, nessa ordem."""
    _confere_rodape(servidor_aceitacao, "/auth/callback?state=x&code=y")


@pytest.mark.aceitacao
def test_A3_5_5_license_identico_ao_upstream():
    """A3.5-5: o LICENSE é idêntico ao do upstream (SHA-256 fixado no Contrato).

    Guarda de regressão, sem a marca de pendente: já vale antes da M3.5.
    """
    conteudo = (RAIZ / "LICENSE").read_bytes()
    assert hashlib.sha256(conteudo).hexdigest() == SHA256_LICENSE_UPSTREAM
