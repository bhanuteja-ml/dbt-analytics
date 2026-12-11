"""Simulate a second source load of member changes (for the SCD2 snapshot demo).

Picks a deterministic set of members and changes their plan_type and/or state,
bumping updated_at to a later timestamp, then rewrites seeds/raw_members.csv.
Run after the first `dbt build`, then `dbt seed --select raw_members` and
`dbt snapshot` to see history rows appear in snap_members.
"""

import csv
import random
from pathlib import Path

SEEDS_DIR = Path(__file__).resolve().parent.parent / "seeds"
CHANGE_TS = "2026-02-01 08:00:00"
PLAN_TYPES = ["ppo", "hmo", "epo", "hdhp"]
STATES = ["TX", "CA", "NY", "FL", "WA", "IL", "CO", "AZ", "NC", "OH"]


def main() -> None:
    rng = random.Random(7)
    path = SEEDS_DIR / "raw_members.csv"
    with path.open() as fh:
        rows = list(csv.DictReader(fh))

    # Work on unique members only; duplicates in the file are left as-is.
    unique_ids = sorted({r["member_id"] for r in rows})
    changed_ids = set(rng.sample(unique_ids, 15))

    n_changed = 0
    for r in rows:
        if r["member_id"] in changed_ids and r["updated_at"] != CHANGE_TS:
            if rng.random() < 0.7:
                r["plan_type"] = rng.choice([p for p in PLAN_TYPES if p != r["plan_type"]])
            if rng.random() < 0.5:
                r["state"] = rng.choice([s for s in STATES if s != r["state"].strip().upper()])
            r["updated_at"] = CHANGE_TS
            n_changed += 1

    with path.open("w", newline="") as fh:
        writer = csv.DictWriter(fh, fieldnames=list(rows[0].keys()))
        writer.writeheader()
        writer.writerows(rows)
    print(f"updated {n_changed} member rows ({len(changed_ids)} members) -> seeds/raw_members.csv")


if __name__ == "__main__":
    main()
