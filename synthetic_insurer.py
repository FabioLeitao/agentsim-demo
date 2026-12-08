"""Gerador de dados sintéticos da Seguradora Ipê (M3.2, ADR-020).

Só biblioteca padrão. A mesma semente gera sempre os mesmos bytes.
"""

import argparse
import datetime
import json
import random
import sys
import unicodedata
from decimal import ROUND_HALF_UP, Decimal
from pathlib import Path

SCHEMA = "seguradora-ipe/1"
DEFAULT_SEED = 20261208
REFERENCE_DATE = datetime.date(2026, 12, 1)
DATA_DIR = Path(__file__).parent / "examples" / "seguradora-ipe"
FILES = ("customers.json", "vehicles.json", "policies.json", "pricing.json")

# Listas fixas: a ordem faz parte do contrato (mudar uma delas muda todos os arquivos).
FIRST_NAMES = (
    "Ana", "Beatriz", "Bruno", "Camila", "Carlos", "Daniel", "Fernanda", "Gabriel",
    "Helena", "Igor", "Juliana", "Lucas", "Mariana", "Paulo", "Rafael", "Renata",
    "Sofia", "Thiago", "Vanessa", "Vitor",
)  # fmt: skip
SURNAMES = (
    "Almeida", "Barbosa", "Cardoso", "Costa", "Dias", "Ferreira", "Gomes", "Lima",
    "Martins", "Melo", "Moura", "Nogueira", "Oliveira", "Pereira", "Rocha", "Santos",
    "Silva", "Souza", "Teixeira", "Vieira",
)  # fmt: skip
CITIES = (
    ("Niterói", "RJ"), ("Rio de Janeiro", "RJ"), ("Petrópolis", "RJ"),
    ("São Paulo", "SP"), ("Campinas", "SP"), ("Belo Horizonte", "MG"),
    ("Juiz de Fora", "MG"), ("Vitória", "ES"), ("Curitiba", "PR"),
    ("Florianópolis", "SC"), ("Porto Alegre", "RS"), ("Salvador", "BA"),
    ("Recife", "PE"), ("Fortaleza", "CE"), ("Goiânia", "GO"), ("Brasília", "DF"),
)  # fmt: skip
# Prêmio anual base em reais, valores fictícios (constante, não sorteada).
VEHICLE_PRICES = (
    ("Fiat", "Argo", "2890.00"),
    ("Chevrolet", "Onix", "3150.00"),
    ("Volkswagen", "Polo", "3240.00"),
    ("Hyundai", "HB20", "3010.00"),
    ("Renault", "Kwid", "2480.00"),
    ("Toyota", "Corolla", "4620.00"),
    ("Jeep", "Renegade", "4380.00"),
    ("Honda", "HR-V", "4890.00"),
)
PARTNERS = (("Corretora Aroeira", "0"), ("Corretora Jacarandá", "10"))
COVERAGE = "Compreensiva"
CURRENCY = "BRL"
EMAIL_DOMAIN = "seguradora-ipe.example"
MIN_CUSTOMERS, MAX_CUSTOMERS = 1, 1000
_LETTERS = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"
_DIGITS = "0123456789"


def render(
    seed: int = DEFAULT_SEED,
    *,
    customers: int = 40,
    reference_date: datetime.date = REFERENCE_DATE,
) -> dict[str, str]:
    """Devolve {nome do arquivo: texto JSON canônico} para os quatro FILES."""
    rng = random.Random(seed)
    people = [_customer(rng, n, reference_date) for n in range(1, customers + 1)]
    _dedupe_cpfs(rng, people)
    vehicles = _vehicles(rng, people, reference_date)
    policies = _policies(rng, vehicles, reference_date)
    pricing = {
        "currency": CURRENCY,
        "vehicles": [{"make": m, "model": o, "basePremium": p} for m, o, p in VEHICLE_PRICES],
        "partners": [{"name": n, "discountPercent": d} for n, d in PARTNERS],
    }
    docs = {
        "customers.json": {"items": people},
        "vehicles.json": {"items": vehicles},
        "policies.json": {"items": policies},
        "pricing.json": pricing,
    }
    return {name: _dump({"schema": SCHEMA, "seed": seed, **doc}) for name, doc in docs.items()}


def _dump(doc: dict) -> str:
    return json.dumps(doc, ensure_ascii=False, sort_keys=True, indent=2) + "\n"


def _add_years(day: datetime.date, years: int) -> datetime.date:
    try:
        return day.replace(year=day.year + years)
    except ValueError:  # 29/02 num ano que não é bissexto
        return day.replace(year=day.year + years, day=28)


def _random_day(rng: random.Random, first: datetime.date, last: datetime.date) -> datetime.date:
    return first + datetime.timedelta(days=rng.randint(0, (last - first).days))


def _ascii(text: str) -> str:
    nfkd = unicodedata.normalize("NFKD", text)
    return "".join(c for c in nfkd if not unicodedata.combining(c)).lower()


def _cpf_check_digit(digits: list[int]) -> int:
    weight = len(digits) + 1
    total = sum(d * (weight - i) for i, d in enumerate(digits))
    return total * 10 % 11 % 10


def _cpf(rng: random.Random) -> str:
    """CPF de formato correto com o 2º dígito verificador errado de propósito."""
    while True:
        base = [rng.randrange(10) for _ in range(9)]
        if len(set(base)) > 1:
            break
    first = _cpf_check_digit(base)
    second = (_cpf_check_digit([*base, first]) + 1) % 10
    d = "".join(map(str, [*base, first, second]))
    return f"{d[:3]}.{d[3:6]}.{d[6:9]}-{d[9:]}"


def _customer(rng: random.Random, number: int, ref: datetime.date) -> dict:
    first_names = rng.sample(FIRST_NAMES, rng.randint(1, 2))
    surnames = rng.sample(SURNAMES, 2)
    cpf = _cpf(rng)
    oldest = _add_years(ref, -81) + datetime.timedelta(days=1)
    birth = _random_day(rng, oldest, _add_years(ref, -18))
    city, state = rng.choice(CITIES)
    number_text = f"{number:04d}"
    return {
        "id": f"CLI-{number_text}",
        "name": " ".join([*first_names, *surnames]),
        "cpf": cpf,
        "birthDate": birth.isoformat(),
        "email": f"{_ascii(first_names[0])}.{_ascii(surnames[-1])}.{number_text}@{EMAIL_DOMAIN}",
        "city": city,
        "state": state,
    }


def _dedupe_cpfs(rng: random.Random, people: list[dict]) -> None:
    seen: list[str] = []
    for person in people:
        while person["cpf"] in seen:
            person["cpf"] = _cpf(rng)
        seen.append(person["cpf"])


def _plate(rng: random.Random) -> str:
    return "".join(
        rng.choice(pool)
        for pool in (_LETTERS, _LETTERS, _LETTERS, _DIGITS, _LETTERS, _DIGITS, _DIGITS)
    )


def _vehicles(rng: random.Random, people: list[dict], ref: datetime.date) -> list[dict]:
    vehicles: list[dict] = []
    plates: set[str] = set()
    for person in people:
        for _ in range(rng.randint(1, 2)):
            make, model, _price = rng.choice(VEHICLE_PRICES)
            year = rng.randint(ref.year - 12, ref.year)
            plate = _plate(rng)
            while plate in plates:
                plate = _plate(rng)
            plates.add(plate)
            vehicles.append(
                {
                    "id": f"VEI-{len(vehicles) + 1:04d}",
                    "customerId": person["id"],
                    "make": make,
                    "model": model,
                    "year": year,
                    "plate": plate,
                }
            )
    return vehicles


def _premium(base: str, discount: str) -> str:
    net = Decimal(base) * (1 - Decimal(discount) / 100)
    return str(net.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP))


def _policies(rng: random.Random, vehicles: list[dict], ref: datetime.date) -> list[dict]:
    base_by_model = {(make, model): price for make, model, price in VEHICLE_PRICES}
    policies: list[dict] = []
    for vehicle in vehicles:
        current_start = _random_day(rng, _add_years(ref, -1) + datetime.timedelta(days=1), ref)
        starts = [current_start]
        if rng.random() < 0.5:
            starts.insert(0, _add_years(current_start, -1))
        for start in starts:
            partner, discount = rng.choice(PARTNERS)
            end = _add_years(start, 1) - datetime.timedelta(days=1)
            base = base_by_model[(vehicle["make"], vehicle["model"])]
            policies.append(
                {
                    "id": f"APO-{len(policies) + 1:04d}",
                    "customerId": vehicle["customerId"],
                    "vehicleId": vehicle["id"],
                    "partner": partner,
                    "coverage": COVERAGE,
                    "start": start.isoformat(),
                    "end": end.isoformat(),
                    "status": "vencida" if end < ref else "vigente",
                    "basePremium": base,
                    "discountPercent": discount,
                    "premium": _premium(base, discount),
                    "currency": CURRENCY,
                }
            )
    return policies


def load(directory: Path = DATA_DIR) -> dict[str, dict]:
    """Lê os quatro arquivos e devolve {nome sem .json: documento}.

    Levanta ValueError se faltar arquivo, se o JSON for inválido ou se `schema`
    for diferente de SCHEMA.
    """
    docs: dict[str, dict] = {}
    for name in FILES:
        path = Path(directory) / name
        try:
            doc = json.loads(path.read_text(encoding="utf-8"))
        except OSError as error:
            raise ValueError(f"{name}: não foi possível ler ({error})") from error
        except json.JSONDecodeError as error:
            raise ValueError(f"{name}: JSON inválido ({error})") from error
        schema = doc.get("schema") if isinstance(doc, dict) else None
        if schema != SCHEMA:
            raise ValueError(f"{name}: schema {schema!r}, esperado {SCHEMA!r}")
        docs[name.removesuffix(".json")] = doc
    return docs


def _customers_arg(text: str) -> int:
    try:
        value = int(text)
    except ValueError:
        raise argparse.ArgumentTypeError(f"inteiro inválido: {text!r}") from None
    if not MIN_CUSTOMERS <= value <= MAX_CUSTOMERS:
        raise argparse.ArgumentTypeError(f"deve ser de {MIN_CUSTOMERS} a {MAX_CUSTOMERS}")
    return value


def main(argv: list[str] | None = None) -> int:
    """CLI: python synthetic_insurer.py [--seed N] [--customers N] [--out PASTA]"""
    parser = argparse.ArgumentParser(description="Gera os dados sintéticos da Seguradora Ipê.")
    parser.add_argument("--seed", type=int, default=DEFAULT_SEED)
    parser.add_argument("--customers", type=_customers_arg, default=40)
    parser.add_argument("--out", type=Path, default=DATA_DIR)
    args = parser.parse_args(argv)
    texts = render(args.seed, customers=args.customers)
    written = []
    try:
        args.out.mkdir(parents=True, exist_ok=True)
        for name in FILES:
            path = args.out / name
            path.write_bytes(texts[name].encode("utf-8"))
            written.append(path)
    except OSError as error:
        print(f"Não foi possível gravar em {args.out}: {error}", file=sys.stderr)
        return 1
    for path in written:
        print(path)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
