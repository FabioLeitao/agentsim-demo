"""Aceitação da M3.2 (gerador de dados sintéticos): desenho docs/desenho/M3.2.md.

Caixa-preta pelo CLI, como um usuário do script: `python synthetic_insurer.py` num
subprocesso, a partir da raiz do repositório, sempre com `--out` numa pasta temporária
(sem `--out` o CLI regravaria os arquivos versionados). Nada do módulo é importado.
"""

import json
import re
import subprocess
import sys
import unicodedata
from pathlib import Path

import pytest

RAIZ = Path(__file__).resolve().parents[2]
SCRIPT = "synthetic_insurer.py"
VERSIONADOS = RAIZ / "examples" / "seguradora-ipe"
ARQUIVOS = ("customers.json", "vehicles.json", "policies.json", "pricing.json")

# Cópia da lista do D3.2-6 (o QA não importa o teste do dev).
KNOWN_REAL_NOMES = (
    "José Sarney",
    "Fernando Collor de Mello",
    "Itamar Franco",
    "Fernando Henrique Cardoso",
    "Luiz Inácio Lula da Silva",
    "Dilma Rousseff",
    "Michel Temer",
    "Jair Messias Bolsonaro",
)
KNOWN_REAL_PLACAS = ("BRA2E19", "ABC1D23", "ABC1234")
KNOWN_REAL_CPFS = ("123.456.789-09", "111.444.777-35")

pendente = pytest.mark.xfail(strict=True, raises=AssertionError, reason="pendente: M3.2")


def _cli(*args, cwd=RAIZ):
    return subprocess.run(
        [sys.executable, SCRIPT, *args],
        cwd=cwd,
        capture_output=True,
        text=True,
        timeout=120,
    )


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
        resto = soma * 10 % 11 % 10
        if resto != digitos[tamanho]:
            return False
    return True


@pytest.mark.aceitacao
def test_validador_de_cpf_do_proprio_teste():
    """Guarda do oráculo: o validador aceita os CPFs de exemplo válidos e recusa os outros."""
    assert _cpf_valido("123.456.789-09")
    assert _cpf_valido("111.444.777-35")
    assert not _cpf_valido("123.456.789-00")
    assert not _cpf_valido("111.444.777-36")


@pytest.mark.aceitacao
@pendente
def test_A3_2_1_mesma_semente_mesmos_bytes(tmp_path):
    pasta_a, pasta_b = tmp_path / "a", tmp_path / "b"
    pasta_a.mkdir()
    pasta_b.mkdir()

    for pasta in (pasta_a, pasta_b):
        rodada = _cli("--seed", "123", "--out", str(pasta))
        assert rodada.returncode == 0, rodada.stderr

    for nome in ARQUIVOS:
        assert (pasta_a / nome).is_file(), f"{nome} não foi gerado"
        assert (pasta_a / nome).read_bytes() == (pasta_b / nome).read_bytes(), nome


@pytest.mark.aceitacao
@pendente
def test_A3_2_2_versionados_sao_reproduziveis(tmp_path):
    rodada = _cli("--out", str(tmp_path))
    assert rodada.returncode == 0, rodada.stderr

    for nome in ARQUIVOS:
        assert (tmp_path / nome).is_file(), f"{nome} não foi gerado"
        assert (VERSIONADOS / nome).is_file(), f"examples/seguradora-ipe/{nome} não existe"
        assert (tmp_path / nome).read_bytes() == (VERSIONADOS / nome).read_bytes(), (
            f"examples/seguradora-ipe/{nome} difere do gerado; rode python {SCRIPT}"
        )


@pytest.mark.aceitacao
@pendente
def test_A3_2_3_versionados_sem_dado_real():
    faltando = [nome for nome in ARQUIVOS if not (VERSIONADOS / nome).is_file()]
    assert not faltando, f"faltam em examples/seguradora-ipe/: {faltando}"

    docs = {nome: json.loads((VERSIONADOS / nome).read_text(encoding="utf-8")) for nome in ARQUIVOS}
    clientes = docs["customers.json"]["items"]
    veiculos = docs["vehicles.json"]["items"]
    assert clientes, "customers.json sem clientes"
    assert veiculos, "vehicles.json sem veículos"

    cpfs = [c["cpf"] for c in clientes]
    assert all(re.fullmatch(r"\d{3}\.\d{3}\.\d{3}-\d{2}", cpf) for cpf in cpfs), cpfs
    validos = [cpf for cpf in cpfs if _cpf_valido(cpf)]
    assert not validos, f"CPFs válidos (podem ser de alguém): {validos}"

    emails = [c["email"] for c in clientes]
    assert all(email.endswith(".example") for email in emails), emails

    nomes_reais = {_sem_acento(n) for n in KNOWN_REAL_NOMES}
    assert not [c["name"] for c in clientes if _sem_acento(c["name"]) in nomes_reais]
    assert not [v["plate"] for v in veiculos if v["plate"] in KNOWN_REAL_PLACAS]
    assert not [cpf for cpf in cpfs if cpf in KNOWN_REAL_CPFS]


@pytest.mark.aceitacao
@pendente
def test_A3_2_4_customers_zero_recusado(tmp_path):
    saida = tmp_path / "saida"
    saida.mkdir()

    rodada = _cli("--customers", "0", "--out", str(saida))

    assert rodada.returncode == 2, rodada.stderr
    assert "--customers" in rodada.stderr, rodada.stderr
    assert list(saida.iterdir()) == []
