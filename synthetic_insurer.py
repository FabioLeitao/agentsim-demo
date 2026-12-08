"""Gerador de dados sintéticos da Seguradora Ipê (M3.2, ADR-020).

Só biblioteca padrão. A mesma semente gera sempre os mesmos bytes.
"""

import datetime
from pathlib import Path

SCHEMA = "seguradora-ipe/1"
DEFAULT_SEED = 20261208
REFERENCE_DATE = datetime.date(2026, 12, 1)
DATA_DIR = Path(__file__).parent / "examples" / "seguradora-ipe"
FILES = ("customers.json", "vehicles.json", "policies.json", "pricing.json")


def render(
    seed: int = DEFAULT_SEED,
    *,
    customers: int = 40,
    reference_date: datetime.date = REFERENCE_DATE,
) -> dict[str, str]:
    """Devolve {nome do arquivo: texto JSON canônico} para os quatro FILES."""
    raise NotImplementedError


def load(directory: Path = DATA_DIR) -> dict[str, dict]:
    """Lê os quatro arquivos e devolve {nome sem .json: documento}.

    Levanta ValueError se faltar arquivo, se o JSON for inválido ou se `schema`
    for diferente de SCHEMA.
    """
    raise NotImplementedError


def main(argv: list[str] | None = None) -> int:
    """CLI: python synthetic_insurer.py [--seed N] [--customers N] [--out PASTA]"""
    raise NotImplementedError


if __name__ == "__main__":
    raise SystemExit(main())
