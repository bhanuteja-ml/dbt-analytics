"""Append a new batch of claims + claim lines (for the incremental-model demo).

Generates 200 new claims dated after the initial load window, with
updated_at timestamps later than anything in the first load, and appends
them to seeds/raw_claims.csv and seeds/raw_claim_lines.csv. Re-seeding and
re-running fct_claims should then process only these new rows.
"""

import csv
import random
from datetime import date, timedelta
from pathlib import Path

SEEDS_DIR = Path(__file__).resolve().parent.parent / "seeds"
PROCEDURE_CODES = ["99213", "99214", "97110", "80053", "85025", "93000", "36415"]
N_NEW_CLAIMS = 200


def read_csv(path: Path) -> list[dict]:
    with path.open() as fh:
        return list(csv.DictReader(fh))


def append_csv(path: Path, rows: list[dict]) -> None:
    with path.open("a", newline="") as fh:
        writer = csv.DictWriter(fh, fieldnames=list(rows[0].keys()))
        writer.writerows(rows)


def main() -> None:
    rng = random.Random(99)
    members = read_csv(SEEDS_DIR / "raw_members.csv")
    providers = read_csv(SEEDS_DIR / "raw_providers.csv")
    claims = read_csv(SEEDS_DIR / "raw_claims.csv")
    lines = read_csv(SEEDS_DIR / "raw_claim_lines.csv")

    member_ids = sorted({m["member_id"] for m in members})
    provider_ids = [p["provider_id"] for p in providers]
    max_claim = max(int(c["claim_id"][1:]) for c in claims if c["claim_id"][1:].isdigit())
    max_line = max(int(l["line_id"][1:]) for l in lines)

    new_claims, new_lines = [], []
    line_seq = max_line
    start = date(2026, 1, 6)  # after the initial 2025 load window
    for i in range(1, N_NEW_CLAIMS + 1):
        claim_id = f"C{max_claim + i:06d}"
        claim_date = start + timedelta(days=rng.randint(0, 20))
        received_date = claim_date + timedelta(days=rng.randint(1, 10))
        status = rng.choice(["paid", "paid", "paid", "denied", "pending"])
        new_claims.append(
            {
                "claim_id": claim_id,
                "member_id": rng.choice(member_ids),
                "provider_id": rng.choice(provider_ids),
                "claim_date": claim_date.isoformat(),
                "received_date": received_date.isoformat(),
                "status": status,
                "updated_at": f"{received_date.isoformat()} 10:15:00",
            }
        )
        for _ in range(rng.randint(1, 4)):
            line_seq += 1
            units = rng.randint(1, 3)
            billed = rng.randint(3000, 300000) * units
            allowed = int(billed * rng.uniform(0.6, 0.9))
            paid = int(allowed * rng.uniform(0.7, 1.0)) if status == "paid" else 0
            new_lines.append(
                {
                    "line_id": f"L{line_seq:07d}",
                    "claim_id": claim_id,
                    "procedure_code": rng.choice(PROCEDURE_CODES),
                    "units": units,
                    "billed_cents": billed,
                    "allowed_cents": allowed,
                    "paid_cents": paid,
                }
            )

    append_csv(SEEDS_DIR / "raw_claims.csv", new_claims)
    append_csv(SEEDS_DIR / "raw_claim_lines.csv", new_lines)
    print(f"appended {len(new_claims)} claims and {len(new_lines)} claim lines")


if __name__ == "__main__":
    main()
