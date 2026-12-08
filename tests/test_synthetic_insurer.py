"""Testes da M3.2 (gerador de dados sintéticos): desenho docs/desenho/M3.2.md.

Um teste por item D3.2-n da especificação, pela interface (`render`, `load`, `main`).
"""

import datetime
import hashlib
import json
import os
import re
import subprocess
import sys
import unicodedata
from decimal import ROUND_HALF_UP, Decimal
from pathlib import Path

import pytest

import synthetic_insurer as si

RAIZ = Path(__file__).resolve().parents[1]
VERSIONADOS = RAIZ / "examples" / "seguradora-ipe"

KNOWN_REAL = {
    "names": (
        "José Sarney",
        "Fernando Collor de Mello",
        "Itamar Franco",
        "Fernando Henrique Cardoso",
        "Luiz Inácio Lula da Silva",
        "Dilma Rousseff",
        "Michel Temer",
        "Jair Messias Bolsonaro",
    ),
    "plates": ("BRA2E19", "ABC1D23", "ABC1234"),
    "cpfs": ("123.456.789-09", "111.444.777-35"),
}


def _docs(seed=si.DEFAULT_SEED, **kwargs):
    textos = si.render(seed, **kwargs)
    return {nome.removesuffix(".json"): json.loads(texto) for nome, texto in textos.items()}


def _sem_acento(texto):
    nfkd = unicodedata.normalize("NFKD", texto)
    return "".join(c for c in nfkd if not unicodedata.combining(c)).casefold()


def _cpf_valido(cpf):
    """Validação oficial dos dois dígitos verificadores do CPF."""
    digitos = [int(c) for c in cpf if c.isdigit()]
    if len(digitos) != 11:
        return False
    for tamanho in (9, 10):
        soma = sum(d * (tamanho + 1 - i) for i, d in enumerate(digitos[:tamanho]))
        if soma * 10 % 11 % 10 != digitos[tamanho]:
            return False
    return True


def _idade(nascimento, referencia):
    anos = referencia.year - nascimento.year
    if (referencia.month, referencia.day) < (nascimento.month, nascimento.day):
        anos -= 1
    return anos


def test_validador_de_cpf_do_proprio_teste():
    """Guarda do oráculo do D3.2-4."""
    assert _cpf_valido("123.456.789-09")
    assert _cpf_valido("111.444.777-35")
    assert not _cpf_valido("123.456.789-00")


def test_D3_2_1_determinismo():
    assert si.render(42) == si.render(42)
    assert si.render(42)["customers.json"] != si.render(43)["customers.json"]
    assert set(si.render(42)) == set(si.FILES)


def test_D3_2_2_sem_dependencia_do_hash():
    codigo = (
        "import hashlib, synthetic_insurer as si\n"
        "for nome, texto in sorted(si.render().items()):\n"
        "    print(nome, hashlib.sha256(texto.encode('utf-8')).hexdigest())\n"
    )
    resumos = []
    for hashseed in ("1", "2"):
        env = {**os.environ, "PYTHONHASHSEED": hashseed, "PYTHONDONTWRITEBYTECODE": "1"}
        rodada = subprocess.run(
            [sys.executable, "-c", codigo],
            cwd=RAIZ,
            env=env,
            capture_output=True,
            text=True,
            timeout=120,
        )
        assert rodada.returncode == 0, rodada.stderr
        resumos.append(rodada.stdout)
    assert resumos[0] == resumos[1]
    assert len(resumos[0].splitlines()) == len(si.FILES)
    esperado = "".join(
        f"{nome} {hashlib.sha256(texto.encode('utf-8')).hexdigest()}\n"
        for nome, texto in sorted(si.render().items())
    )
    assert resumos[0] == esperado


def test_D3_2_3_arquivos_versionados_em_dia():
    gerados = si.render()
    for nome in si.FILES:
        arquivo = VERSIONADOS / nome
        assert arquivo.is_file(), f"falta {arquivo}; rode python synthetic_insurer.py"
        assert arquivo.read_bytes() == gerados[nome].encode("utf-8"), (
            f"examples/seguradora-ipe/{nome} desatualizado; rode python synthetic_insurer.py"
        )


def test_D3_2_4_cpf_nao_e_de_ninguem():
    cpfs = [c["cpf"] for c in _docs(customers=1000)["customers"]["items"]]
    assert all(re.fullmatch(r"\d{3}\.\d{3}\.\d{3}-\d{2}", cpf) for cpf in cpfs)
    assert not [cpf for cpf in cpfs if _cpf_valido(cpf)]
    assert len(set(cpfs)) == len(cpfs)
    assert not [cpf for cpf in cpfs if len(set(re.sub(r"\D", "", cpf))) == 1]


def test_D3_2_5_email_nao_existe():
    emails = [c["email"] for c in _docs(customers=1000)["customers"]["items"]]
    assert all(e.endswith("@seguradora-ipe.example") for e in emails)
    assert all(e.isascii() for e in emails)
    assert len(set(emails)) == len(emails)


def test_D3_2_6_lista_de_dados_reais_conhecidos():
    docs = _docs()
    nomes = {_sem_acento(c["name"]) for c in docs["customers"]["items"]}
    placas = {v["plate"] for v in docs["vehicles"]["items"]}
    cpfs = {c["cpf"] for c in docs["customers"]["items"]}
    assert not nomes & {_sem_acento(n) for n in KNOWN_REAL["names"]}
    assert not placas & set(KNOWN_REAL["plates"])
    assert not cpfs & set(KNOWN_REAL["cpfs"])


@pytest.mark.parametrize("quantidade", [40, 1000])
def test_D3_2_7_consistencia(quantidade):
    docs = _docs(customers=quantidade)
    clientes = {c["id"]: c for c in docs["customers"]["items"]}
    veiculos = {v["id"]: v for v in docs["vehicles"]["items"]}
    apolices = docs["policies"]["items"]
    precos = docs["pricing"]
    modelos = {(p["make"], p["model"]) for p in precos["vehicles"]}
    parceiros = {p["name"] for p in precos["partners"]}

    assert len(clientes) == quantidade
    por_cliente = {}
    for v in veiculos.values():
        assert v["customerId"] in clientes
        assert (v["make"], v["model"]) in modelos
        por_cliente[v["customerId"]] = por_cliente.get(v["customerId"], 0) + 1
    assert set(por_cliente) == set(clientes)
    assert all(n in (1, 2) for n in por_cliente.values())

    placas = [v["plate"] for v in veiculos.values()]
    assert len(set(placas)) == len(placas)
    assert all(re.fullmatch(r"[A-Z]{3}[0-9][A-Z][0-9]{2}", p) for p in placas)

    vigentes = {}
    for a in apolices:
        assert a["vehicleId"] in veiculos
        assert veiculos[a["vehicleId"]]["customerId"] == a["customerId"]
        assert a["partner"] in parceiros
        assert a["coverage"] == "Compreensiva"
        assert a["currency"] == "BRL"
        fim = datetime.date.fromisoformat(a["end"])
        esperado = "vencida" if fim < si.REFERENCE_DATE else "vigente"
        assert a["status"] == esperado
        if a["status"] == "vigente":
            vigentes[a["vehicleId"]] = vigentes.get(a["vehicleId"], 0) + 1
    assert vigentes == dict.fromkeys(veiculos, 1)


def test_D3_2_8_preco():
    docs = _docs(customers=200)
    base_por_modelo = {
        (p["make"], p["model"]): p["basePremium"] for p in docs["pricing"]["vehicles"]
    }
    veiculos = {v["id"]: v for v in docs["vehicles"]["items"]}
    for a in docs["policies"]["items"]:
        v = veiculos[a["vehicleId"]]
        assert a["basePremium"] == base_por_modelo[(v["make"], v["model"])]
        base = Decimal(a["basePremium"])
        desconto = Decimal(a["discountPercent"])
        liquido = (base * (1 - desconto / 100)).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
        assert a["premium"] == str(liquido)
        assert re.fullmatch(r"\d+\.\d{2}", a["premium"])


def test_D3_2_9_faixas():
    seed = 99
    docs = _docs(seed, customers=300)
    ref = si.REFERENCE_DATE
    for c in docs["customers"]["items"]:
        assert 18 <= _idade(datetime.date.fromisoformat(c["birthDate"]), ref) <= 80
    for v in docs["vehicles"]["items"]:
        assert ref.year - 12 <= v["year"] <= ref.year
    for doc in docs.values():
        assert doc["schema"] == "seguradora-ipe/1"
        assert doc["seed"] == seed


def test_D3_2_10_load_pasta_versionada():
    docs = si.load()
    assert set(docs) == {"customers", "vehicles", "policies", "pricing"}


def _pasta_gerada(tmp_path):
    for nome, texto in si.render(5, customers=2).items():
        (tmp_path / nome).write_text(texto, encoding="utf-8")
    return tmp_path


def test_D3_2_10_load_arquivo_faltando(tmp_path):
    pasta = _pasta_gerada(tmp_path)
    (pasta / "vehicles.json").unlink()
    with pytest.raises(ValueError, match="vehicles.json"):
        si.load(pasta)


def test_D3_2_10_load_json_invalido(tmp_path):
    pasta = _pasta_gerada(tmp_path)
    (pasta / "policies.json").write_text("{não é json", encoding="utf-8")
    with pytest.raises(ValueError, match="policies.json"):
        si.load(pasta)


def test_D3_2_10_load_schema_errado(tmp_path):
    pasta = _pasta_gerada(tmp_path)
    doc = json.loads((pasta / "pricing.json").read_text(encoding="utf-8"))
    doc["schema"] = "seguradora-ipe/0"
    (pasta / "pricing.json").write_text(json.dumps(doc), encoding="utf-8")
    with pytest.raises(ValueError, match="pricing.json"):
        si.load(pasta)


def test_D3_2_11_cli_grava_os_arquivos(tmp_path, capsys):
    assert si.main(["--seed", "7", "--customers", "3", "--out", str(tmp_path)]) == 0
    esperado = si.render(7, customers=3)
    for nome in si.FILES:
        assert (tmp_path / nome).read_bytes() == esperado[nome].encode("utf-8")
    assert len(capsys.readouterr().out.splitlines()) == len(si.FILES)


@pytest.mark.parametrize("args", [["--customers", "0"], ["--seed", "abc"]])
def test_D3_2_11_cli_argumento_invalido(tmp_path, args):
    with pytest.raises(SystemExit) as saida:
        si.main([*args, "--out", str(tmp_path)])
    assert saida.value.code == 2
    assert list(tmp_path.iterdir()) == []


def test_D3_2_11_cli_pasta_sem_gravacao(tmp_path, capsys):
    arquivo = tmp_path / "arquivo.txt"
    arquivo.write_text("x", encoding="utf-8")
    assert si.main(["--out", str(arquivo / "saida")]) == 1
    assert "Não foi possível gravar em" in capsys.readouterr().err


def test_D3_2_12_fim_de_linha():
    linhas = (RAIZ / ".gitattributes").read_text(encoding="utf-8").splitlines()
    assert ["examples/seguradora-ipe/*.json", "text", "eol=lf"] in [
        linha.split() for linha in linhas
    ]
    for nome in si.FILES:
        arquivo = VERSIONADOS / nome
        assert arquivo.is_file(), f"falta {arquivo}"
        assert b"\r" not in arquivo.read_bytes(), nome
