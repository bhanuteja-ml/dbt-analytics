"""Generate deterministic synthetic healthcare-claims seed data for dbt-analytics.

The data is entirely synthetic (seeded RNG, invented names) and intentionally
contains the kind of messiness a staging layer exists to clean up:

- duplicate member rows and duplicate claim lines
- a handful of claim lines with negative paid amounts (invalid source rows)
- a few orphan claim lines whose claim_id does not exist in raw_claims
- inconsistent casing / stray whitespace in state and status values
- nulls in non-key attributes (provider specialty, member gender)

Run:  python scripts/generate_seed_data.py
Output: seeds/raw_members.csv, seeds/raw_providers.csv,
        seeds/raw_claims.csv, seeds/raw_claim_lines.csv
"""

import csv
import random
from datetime import date, timedelta
from pathlib import Path

SEED = 42
SEEDS_DIR = Path(__file__).resolve().parent.parent / "seeds"

FIRST_NAMES = [
    "Ava", "Liam", "Maya", "Noah", "Priya", "Ethan", "Sofia", "Lucas",
    "Amara", "Owen", "Nina", "Caleb", "Ruth", "Diego", "Hana", "Marcus",
    "Lena", "Tomas", "Ivy", "Felix", "Grace", "Omar", "June", "Victor",
]
LAST_NAMES = [
    "Sharma", "Garcia", "Kim", "Novak", "Haddad", "Osei", "Larsen", "Patel",
    "Murphy", "Tanaka", "Novikova", "Bennett", "Costa", "Reyes", "Fischer",
    "Ahmed", "Lindqvist", "Ortiz", "Weber", "Nakamura", "Singh", "Brooks",
]
STATES = ["TX", "CA", "NY", "FL", "WA", "IL", "CO", "AZ", "NC", "OH"]
PLAN_TYPES = ["ppo", "hmo", "epo", "hdhp"]
SPECIALTIES = [
    "Family Medicine", "Cardiology", "Orthopedics", "Dermatology",
    "Radiology", "Pediatrics", "Internal Medicine", "Physical Therapy",
]
PROCEDURE_CODES = [
    "99213", "99214", "97110", "70553", "80053", "85025", "93000",
    "27447", "12001", "36415", "90686", "G0439",
]
CLAIM_STATUSES = ["paid", "paid", "paid", "paid", "denied", "pending", "adjusted"]

N_MEMBERS = 800
N_PROVIDERS = 60
N_CLAIMS = 4000

BASE_LOAD_TS = "2026-01-05 08:00:00"  # initial warehouse load timestamp


def messy_state(rng: random.Random, state: str) -> str:
    """Occasionally return a state with casing/whitespace noise."""
    r = rng.random()
    if r < 0.05:
        return state.lower()
    if r < 0.08:
        return f" {state} "
    return state


def gen_members(rng: random.Random) -> list[dict]:
    members = []
    for i in range(1, N_MEMBERS + 1):
        enrolled = date(2023, 1, 1) + timedelta(days=rng.randint(0, 900))
        dob = date(1955, 1, 1) + timedelta(days=rng.randint(0, 365 * 55))
        members.append(
            {
                "member_id": f"M{i:05d}",
                "first_name": rng.choice(FIRST_NAMES),
                "last_name": rng.choice(LAST_NAMES),
                "date_of_birth": dob.isoformat(),
                "gender": rng.choice(["F", "M", "F", "M", ""]) ,
                "state": messy_state(rng, rng.choice(STATES)),
                "plan_type": rng.choice(PLAN_TYPES),
                "enrolled_date": enrolled.isoformat(),
                "updated_at": BASE_LOAD_TS,
            }
        )
    # ~2% exact duplicate rows, as a source system re-send would produce.
    dupes = [dict(m) for m in rng.sample(members, 16)]
    members.extend(dupes)
    rng.shuffle(members)
    return members


def gen_providers(rng: random.Random) -> list[dict]:
    providers = []
    for i in range(1, N_PROVIDERS + 1):
        providers.append(
            {
                "provider_id": f"P{i:04d}",
                "provider_name": f"{rng.choice(LAST_NAMES)} Medical Group {i}",
                "specialty": rng.choice(SPECIALTIES) if rng.random() > 0.08 else "",
                "state": messy_state(rng, rng.choice(STATES)),
                "updated_at": BASE_LOAD_TS,
            }
        )
    return providers


def gen_claims_and_lines(rng: random.Random, members: list[dict], providers: list[dict]):
    member_ids = sorted({m["member_id"] for m in members})
    provider_ids = [p["provider_id"] for p in providers]
    claims, lines = [], []
    line_seq = 0
    start = date(2025, 1, 1)

    for i in range(1, N_CLAIMS + 1):
        claim_id = f"C{i:06d}"
        claim_date = start + timedelta(days=rng.randint(0, 364))
        received_date = claim_date + timedelta(days=rng.randint(1, 21))
        status = rng.choice(CLAIM_STATUSES)
        claims.append(
            {
                "claim_id": claim_id,
                "member_id": rng.choice(member_ids),
                "provider_id": rng.choice(provider_ids),
                "claim_date": claim_date.isoformat(),
                "received_date": received_date.isoformat(),
                "status": status.upper() if rng.random() < 0.04 else status,
                "updated_at": f"{received_date.isoformat()} 09:30:00",
            }
        )

        n_lines = rng.randint(1, 5)
        for _ in range(n_lines):
            line_seq += 1
            units = rng.randint(1, 4)
            billed_cents = rng.randint(2500, 450000) * units
            allowed_cents = int(billed_cents * rng.uniform(0.55, 0.92))
            if status in ("paid", "adjusted"):
                paid_cents = int(allowed_cents * rng.uniform(0.70, 1.0))
            else:
                paid_cents = 0
            lines.append(
                {
                    "line_id": f"L{line_seq:07d}",
                    "claim_id": claim_id,
                    "procedure_code": rng.choice(PROCEDURE_CODES),
                    "units": units,
                    "billed_cents": billed_cents,
                    "allowed_cents": allowed_cents,
                    "paid_cents": paid_cents,
                }
            )

    # Messiness: duplicate lines (~1%), a few invalid negative-paid lines,
    # and a few orphan lines pointing at claims that do not exist.
    lines.extend(dict(l) for l in rng.sample(lines, 120))
    for j in range(10):
        line_seq += 1
        lines.append(
            {
                "line_id": f"L{line_seq:07d}",
                "claim_id": rng.choice(claims)["claim_id"],
                "procedure_code": rng.choice(PROCEDURE_CODES),
                "units": 1,
                "billed_cents": 12000,
                "allowed_cents": 9000,
                "paid_cents": -4500,  # invalid source row; staging must drop it
            }
        )
    for j in range(6):
        line_seq += 1
        lines.append(
            {
                "line_id": f"L{line_seq:07d}",
                "claim_id": f"C9{j:05d}",  # orphan: no such claim
                "procedure_code": rng.choice(PROCEDURE_CODES),
                "units": 1,
                "billed_cents": 8000,
                "allowed_cents": 6000,
                "paid_cents": 5000,
            }
        )
    rng.shuffle(lines)
    return claims, lines


def write_csv(path: Path, rows: list[dict]) -> None:
    with path.open("w", newline="") as fh:
        writer = csv.DictWriter(fh, fieldnames=list(rows[0].keys()))
        writer.writeheader()
        writer.writerows(rows)
    print(f"wrote {len(rows):>6} rows -> {path.relative_to(SEEDS_DIR.parent)}")


def main() -> None:
    rng = random.Random(SEED)
    SEEDS_DIR.mkdir(parents=True, exist_ok=True)
    members = gen_members(rng)
    providers = gen_providers(rng)
    claims, lines = gen_claims_and_lines(rng, members, providers)
    write_csv(SEEDS_DIR / "raw_members.csv", members)
    write_csv(SEEDS_DIR / "raw_providers.csv", providers)
    write_csv(SEEDS_DIR / "raw_claims.csv", claims)
    write_csv(SEEDS_DIR / "raw_claim_lines.csv", lines)


if __name__ == "__main__":
    main()
