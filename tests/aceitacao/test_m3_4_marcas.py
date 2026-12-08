"""Aceitação da M3.4 (varredura de marcas reais): desenho docs/desenho/M3.4.md.

Caixa-preta: a página `/`, os arquivos `.js` e `.css` que ela referencia e as respostas da
API são pedidos por HTTP a um servidor de verdade iniciado pela fixture
`servidor_aceitacao` (estado novo, sem login). Este arquivo está no EXCLUDED do teste do
dev (`tests/test_marcas_reais.py`), porque precisa citar as marcas.
"""

import re
from html.parser import HTMLParser
from urllib.parse import urlsplit

import httpx
import pytest

# Lista curta própria da aceitação (desenho, "Especificação para a aceitação do QA").
LISTA = (
    ("seguradora do estilo copiado", re.compile(r"\baxa\b", re.IGNORECASE)),
    ("parceiro atual", re.compile(r"\byuzzu\b", re.IGNORECASE)),
    ("parceiro atual", re.compile(r"\bING\b")),  # sensível à caixa: "ing" é sufixo comum
    ("paleta copiada", re.compile(r"#(00008f|ec000a)", re.IGNORECASE)),
)
# URIs data: em base64 podem conter a sigla entre "+" e "/" (limites de palavra); o
# desenho manda tirá-los antes de casar (Contrato, "Antes de casar").
DATA_URI = re.compile(r"data:[\w/+.-]+;base64,[A-Za-z0-9+/=]+")

PARCEIROS = ("Corretora Aroeira", "Corretora Jacarandá")
# Desenho revisado da M3.4 (commit 3ef49e7): o A3.4-2 não confere o sufixo "· Motor Quote"
# do nome do time (a M3.3 o traduz); só exige que o nome comece pelo parceiro.
TIMES = PARCEIROS
PRIMARY = "#152653"
SECONDARY = "#1269EB"

pendente = pytest.mark.xfail(strict=True, raises=AssertionError, reason="pendente: M3.4")


def _achados(origem, texto):
    texto = DATA_URI.sub("", texto)
    return [
        f"{origem}: {rotulo} ({m.group(0)!r})"
        for rotulo, regex in LISTA
        for m in regex.finditer(texto)
    ]


class _Recursos(HTMLParser):
    """Junta os `src` de <script> e os `href` de <link> da página."""

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.urls = []

    def handle_starttag(self, tag, attrs):
        atributos = dict(attrs)
        if tag == "script" and atributos.get("src"):
            self.urls.append(atributos["src"])
        elif tag == "link" and atributos.get("href"):
            self.urls.append(atributos["href"])


def _instalar_demo(cliente):
    resposta = cliente.post(
        "/api/brains/pricing-demo", json={"model": "modelo-teste", "connection": "api"}
    )
    assert resposta.status_code == 200, resposta.text
    return resposta


def _tabela(markdown, secao):
    """Linhas (lista de células) da primeira tabela da seção `## <secao>`, sem cabeçalho."""
    bloco = re.search(rf"^## {re.escape(secao)}\s*$(.*?)(?=^## |\Z)", markdown, re.M | re.S)
    assert bloco, f"seção '## {secao}' não encontrada"
    linhas = [
        [c.strip() for c in linha.strip().strip("|").split("|")]
        for linha in bloco.group(1).splitlines()
        if linha.strip().startswith("|")
    ]
    return [linha for linha in linhas[1:] if not set("".join(linha)) <= set("-: ")]


@pytest.mark.aceitacao
@pendente
def test_A3_4_1_pagina_e_recursos_sem_marca(servidor_aceitacao):
    with httpx.Client(base_url=servidor_aceitacao, timeout=30) as cliente:
        pagina = cliente.get("/")
        assert pagina.status_code == 200
        html = pagina.content.decode("utf-8")

        parser = _Recursos()
        parser.feed(html)
        locais = []
        for url in parser.urls:
            partes = urlsplit(url)
            # Recursos externos ficam de fora: o contêiner de testes não tem rede.
            if partes.scheme or partes.netloc:
                continue
            if partes.path.endswith((".js", ".css")):
                locais.append(partes.path)
        assert any(p.endswith(".js") for p in locais), parser.urls
        assert any(p.endswith(".css") for p in locais), parser.urls

        achados = _achados("/", html)
        for caminho in locais:
            recurso = cliente.get(caminho if caminho.startswith("/") else "/" + caminho)
            assert recurso.status_code == 200, caminho
            achados += _achados(caminho, recurso.content.decode("utf-8"))

    assert not achados, "\n".join(achados)


@pytest.mark.aceitacao
@pendente
def test_A3_4_2_demo_de_precos_com_parceiros_ficticios(servidor_aceitacao):
    with httpx.Client(base_url=servidor_aceitacao, timeout=30) as cliente:
        criado = _instalar_demo(cliente)
        estado = cliente.get("/api/state")
        brains = cliente.get("/api/brains")
    assert estado.status_code == 200
    assert brains.status_code == 200

    times = estado.json().get("teams", [])
    for parceiro in TIMES:
        do_parceiro = [t for t in times if t.get("quotePartner") == parceiro]
        assert len(do_parceiro) == 1, times
        assert str(do_parceiro[0].get("name", "")).startswith(parceiro), do_parceiro

    id_precos = criado.json().get("id")
    documento = next((b for b in brains.json() if b.get("id") == id_precos), None)
    assert documento is not None, f"Brain {id_precos!r} não está em /api/brains"
    parceiros = [linha[0] for linha in _tabela(documento["markdown"], "Partners")]
    for nome in PARCEIROS:
        assert nome in parceiros, parceiros

    achados = (
        _achados("POST /api/brains/pricing-demo", criado.text)
        + _achados("GET /api/state", estado.text)
        + _achados("GET /api/brains", brains.text)
    )
    assert not achados, "\n".join(achados)


@pytest.mark.aceitacao
@pendente
def test_A3_4_3_paleta_do_editorial(servidor_aceitacao):
    with httpx.Client(base_url=servidor_aceitacao, timeout=30) as cliente:
        _instalar_demo(cliente)
        brains = cliente.get("/api/brains")
    assert brains.status_code == 200

    editorial = next((b for b in brains.json() if b.get("id") == "quote-editorial-demo"), None)
    assert editorial is not None, [b.get("id") for b in brains.json()]
    paleta = {linha[0]: linha[1] for linha in _tabela(editorial["markdown"], "Palette")}
    assert paleta.get("Primary", "").upper() == PRIMARY.upper(), paleta
    assert paleta.get("Secondary", "").upper() == SECONDARY.upper(), paleta
