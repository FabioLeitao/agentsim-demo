"""Testes de tela da M3.5 (atribuição): desenho docs/desenho/M3.5.md, D3.5-1 a D3.5-11.

As três linhas do rodapé são constantes deste teste, nunca importadas do código: se o
código mudar o texto, o teste quebra.
"""

import hashlib
import html
import json
import re
import subprocess
import sys
from html.parser import HTMLParser
from pathlib import Path

import httpx

import auth

RAIZ = Path(__file__).resolve().parents[1]

LINHA_AUTOR = "Created in 2026 by Felippe da Silva Ferrão - felippeferrao@wabix.net"
LINHA_WABIX = "Powered By Wabix"
# Suposição da pergunta em aberto P12: se o cliente mudar o crédito, muda só esta constante.
LINHA_OPERADOR = (
    "Versão modificada por Fabio Tavares Leitao (2026) — fork independente, sem vínculo com a Wabix"
)
TRES_LINHAS = (LINHA_AUTOR, LINHA_WABIX, LINHA_OPERADOR)

SHA256_LICENSE = "ae71a0246d688e7072d0ae33aeb5eb3c688dad476cfe3ed3f008a143cd5782ee"
MARCA_BLOCO = "agentsim-license"

# Páginas de static/ cujo rodapé é conferido por este arquivo (D3.5-2 e D3.5-5).
PAGINAS_CONFERIDAS = {"index.html", "architecture.html"}

META_UTF8 = re.compile(rb"<meta\s+charset\s*=\s*[\"']?utf-8[\"']?\s*/?>", re.IGNORECASE)
CONTENT_TYPE_UTF8 = re.compile(r"text/html\s*;\s*charset\s*=\s*utf-8", re.IGNORECASE)


def _normaliza(texto):
    return re.sub(r"\s+", " ", html.unescape(texto)).strip()


class _Blocos(HTMLParser):
    """Texto visível de cada <footer> e de cada bloco data-attribution, e o do documento."""

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.blocos = []  # (tag, atributos, texto visível)
        self.texto = []
        self._abertos = []  # [tag, atributos, profundidade, partes]
        self._oculto = 0

    def handle_starttag(self, tag, attrs):
        if tag in ("script", "style"):
            self._oculto += 1
            return
        for aberto in self._abertos:
            if aberto[0] == tag:
                aberto[2] += 1
        atributos = dict(attrs)
        if tag == "footer" or atributos.get("data-attribution") == MARCA_BLOCO:
            self._abertos.append([tag, atributos, 1, []])

    def handle_endtag(self, tag):
        if tag in ("script", "style"):
            self._oculto = max(0, self._oculto - 1)
            return
        for aberto in list(self._abertos):
            if aberto[0] == tag:
                aberto[2] -= 1
                if aberto[2] == 0:
                    self._abertos.remove(aberto)
                    self.blocos.append((aberto[0], aberto[1], _normaliza(" ".join(aberto[3]))))

    def handle_data(self, data):
        if self._oculto:
            return
        self.texto.append(data)
        for aberto in self._abertos:
            aberto[3].append(data)


def _analisa(documento):
    parser = _Blocos()
    parser.feed(documento)
    parser.close()
    return parser


def _em_ordem(texto, linhas=TRES_LINHAS):
    posicao = 0
    for linha in linhas:
        achou = texto.find(linha, posicao)
        if achou < 0:
            return False
        posicao = achou + len(linha)
    return True


def _confere_rodape(documento, so_marcado=False):
    blocos = _analisa(documento).blocos
    if so_marcado:
        blocos = [b for b in blocos if b[1].get("data-attribution") == MARCA_BLOCO]
    else:
        blocos = [b for b in blocos if b[0] == "footer"]
    textos = [b[2] for b in blocos]
    assert any(_em_ordem(t) for t in textos), (
        f"nenhum rodapé com as três linhas na ordem; achados: {textos!r}"
    )


def _get(base, caminho):
    resposta = httpx.get(base + caminho, timeout=20, follow_redirects=False)
    assert resposta.status_code == 200, f"GET {caminho} devolveu {resposta.status_code}"
    return resposta


def _sha256(caminho):
    return hashlib.sha256(caminho.read_bytes()).hexdigest()


def test_D3_5_1_license_intacto():
    """D3.5-1: o LICENSE tem o SHA-256 do upstream e o copyright do autor."""
    licenca = RAIZ / "LICENSE"
    assert _sha256(licenca) == SHA256_LICENSE
    assert "Copyright (c) 2026 Felippe da Silva Ferrão" in licenca.read_text(encoding="utf-8")


def test_D3_5_2_rodape_da_aplicacao():
    """D3.5-2: o <footer class="app-footer"> do index.html tem as três linhas e o mailto."""
    documento = (RAIZ / "static" / "index.html").read_text(encoding="utf-8")
    rodapes = [
        b
        for b in _analisa(documento).blocos
        if b[0] == "footer" and b[1].get("class") == "app-footer"
    ]
    assert len(rodapes) == 1, f"esperava um footer.app-footer, achei {len(rodapes)}"
    assert _em_ordem(rodapes[0][2]), f"rodapé sem as três linhas na ordem: {rodapes[0][2]!r}"
    trecho = documento[documento.index('<footer class="app-footer"') :]
    trecho = trecho[: trecho.index("</footer>")]
    assert 'href="mailto:felippeferrao@wabix.net"' in trecho


def test_D3_5_3_rodape_do_login(servidor_aceitacao):
    """D3.5-3: GET /login responde 200 com as três linhas, na ordem, num <footer>."""
    _confere_rodape(_get(servidor_aceitacao, "/login").content.decode("utf-8"))


def test_D3_5_4_rodape_do_retorno_oauth(servidor_aceitacao, monkeypatch):
    """D3.5-4: o /auth/callback com erro tem o rodapé e a mensagem de erro continua escapada."""
    _confere_rodape(
        _get(servidor_aceitacao, "/auth/callback?state=x&code=y").content.decode("utf-8")
    )

    def falha(_consulta):
        raise ValueError('<script>alert("x")</script> & "aspas"')

    monkeypatch.setattr(auth, "callback", falha)
    documento = _get(servidor_aceitacao, "/auth/callback?state=x&code=y").content.decode("utf-8")
    assert "&lt;script&gt;alert(&quot;x&quot;)&lt;/script&gt; &amp; &quot;aspas&quot;" in documento
    assert '<script>alert("x")' not in documento
    _confere_rodape(documento)


def test_D3_5_5_rodape_do_mapa_da_arquitetura(servidor_aceitacao):
    """D3.5-5: GET /architecture.html tem as três linhas no bloco data-attribution."""
    documento = _get(servidor_aceitacao, "/architecture.html").content.decode("utf-8")
    _confere_rodape(documento, so_marcado=True)


def test_D3_5_6_toda_pagina_de_static_e_conferida():
    """D3.5-6: todo static/*.html está na lista de páginas conferidas por este arquivo."""
    paginas = {p.name for p in (RAIZ / "static").glob("*.html")}
    assert paginas, "static/ sem nenhuma página HTML"
    sem_conferencia = paginas - PAGINAS_CONFERIDAS
    assert not sem_conferencia, f"páginas sem conferência do rodapé: {sorted(sem_conferencia)}"
    _confere_rodape(
        (RAIZ / "static" / "architecture.html").read_text(encoding="utf-8"), so_marcado=True
    )
    _confere_rodape((RAIZ / "static" / "index.html").read_text(encoding="utf-8"))


def _regras_do_rodape(css):
    css = re.sub(r"/\*.*?\*/", "", css, flags=re.S)
    for seletor, corpo in re.findall(r"([^{}]+)\{([^{}]*)\}", css):
        if ".app-footer" in seletor:
            yield seletor.strip(), corpo


def _px(valor):
    achou = re.match(r"\s*([\d.]+)\s*(px|rem|em)?\s*(!important)?\s*$", valor)
    if not achou:
        return None
    numero = float(achou.group(1))
    return numero if achou.group(2) in (None, "px") else numero * 16


def test_D3_5_7_estilo_nao_esconde_o_rodape():
    """D3.5-7: nenhuma regra de .app-footer esconde o rodapé ou o deixa menor que 11px."""
    regras = list(_regras_do_rodape((RAIZ / "static" / "style.css").read_text(encoding="utf-8")))
    assert any(s == ".app-footer" for s, _ in regras), "sem regra .app-footer no style.css"
    problemas = []
    for seletor, corpo in regras:
        for declaracao in corpo.split(";"):
            if ":" not in declaracao:
                continue
            nome, valor = (p.strip().lower() for p in declaracao.split(":", 1))
            if nome == "display" and valor.startswith("none"):
                problemas.append((seletor, declaracao.strip()))
            elif nome == "visibility" and valor.startswith(("hidden", "collapse")):
                problemas.append((seletor, declaracao.strip()))
            elif nome == "opacity" and re.match(r"0*(\.0*)?\s*(!important)?$", valor):
                problemas.append((seletor, declaracao.strip()))
            elif nome == "font-size":
                tamanho = _px(valor)
                if tamanho is None or tamanho < 11:
                    problemas.append((seletor, declaracao.strip()))
    assert not problemas, f"regras que escondem ou encolhem o rodapé: {problemas}"


def _roda_add_footer(arquivo):
    return subprocess.run(
        [sys.executable, str(RAIZ / "scripts" / "add-footer.py"), str(arquivo)],
        capture_output=True,
        text=True,
        timeout=30,
    )


def test_D3_5_8_add_footer_idempotente_e_falha_sem_body(tmp_path):
    """D3.5-8: rodado duas vezes, um bloco só; sem </body>, sai com 1 sem mexer no arquivo."""
    pagina = tmp_path / "pagina.html"
    pagina.write_bytes(b"<!doctype html><html><body><p>oi</p></body></html>\n")
    for _ in range(2):
        resultado = _roda_add_footer(pagina)
        assert resultado.returncode == 0, resultado.stderr
    conteudo = pagina.read_text(encoding="utf-8")
    assert conteudo.count(f'data-attribution="{MARCA_BLOCO}"') == 1
    assert conteudo.index(MARCA_BLOCO) < conteudo.rindex("</body>")
    _confere_rodape(conteudo, so_marcado=True)

    sem_body = tmp_path / "sem-body.html"
    original = b"<!doctype html><html><p>sem fechamento do body</p></html>\n"
    sem_body.write_bytes(original)
    resultado = _roda_add_footer(sem_body)
    assert resultado.returncode == 1
    assert sem_body.read_bytes() == original


def test_D3_5_9_marcas_preservadas():
    """D3.5-9: o título tem "AgentSim" e o logo da Wabix continua na aplicação."""
    documento = (RAIZ / "static" / "index.html").read_text(encoding="utf-8")
    titulo = re.search(r"<title\s*>(.*?)</title\s*>", documento, re.S)
    assert titulo and "AgentSim" in titulo.group(1)
    assert '<img src="/wabix-logo.png"' in documento


def test_D3_5_10_prova_do_mapa_e_build():
    """D3.5-10: o verification.json acompanha o HTML pós-processado e o build chama o script."""
    prova = json.loads((RAIZ / "architecture" / "verification.json").read_text(encoding="utf-8"))
    assert prova.get("outputSha256") == _sha256(RAIZ / "static" / "architecture.html")
    assert prova.get("postProcess") == "scripts/add-footer.py"

    script = (RAIZ / "scripts" / "build-architecture.sh").read_text(encoding="utf-8")
    copia = script.find("cp work/architecture-build/architecture.html static/architecture.html")
    chamada = script.find("scripts/add-footer.py static/architecture.html")
    gravacao = script.find("architecture/verification.json")
    assert copia >= 0 and gravacao >= 0
    assert copia < chamada < gravacao, (copia, chamada, gravacao)
    assert "'postProcess':'scripts/add-footer.py'" in script


def test_D3_5_11_paginas_declaram_utf8(servidor_aceitacao):
    """D3.5-11: as quatro páginas declaram UTF-8 e mostram os acentos certos."""
    por_cabecalho = ("/login", "/auth/callback?state=x&code=y")
    por_meta = ("/", "/architecture.html")
    for caminho in por_cabecalho + por_meta:
        resposta = _get(servidor_aceitacao, caminho)
        if caminho in por_cabecalho:
            tipo = resposta.headers.get("content-type", "")
            assert CONTENT_TYPE_UTF8.fullmatch(tipo.strip()), f"{caminho}: Content-Type {tipo!r}"
        else:
            assert META_UTF8.search(resposta.content[:1024]), f"{caminho}: sem meta charset utf-8"
        texto = _normaliza(" ".join(_analisa(resposta.content.decode("utf-8")).texto))
        assert _em_ordem(texto, (LINHA_AUTOR, LINHA_OPERADOR)), f"{caminho}: acentos ou linhas"
