"""Replace close Java neighbours before building the definitive 500-case release."""

import csv
import json
from pathlib import Path
from scripts.build_corpus import DATA


def select():
    path = DATA / "task1_lint/sources.jsonl"
    source = list(map(json.loads, path.read_text(encoding="utf-8").splitlines()))
    screen = Path("results/java-screen.csv")
    with screen.open(encoding="utf-8", newline="") as f:
        audit = {r["id"]: r for r in csv.DictReader(f)}
    proposed = list(
        map(
            json.loads,
            Path("runs/java-candidates.jsonl").read_text(encoding="utf-8").splitlines(),
        )
    )
    if set(audit) != {c["case_id"] for c in proposed} or len(audit) != 110:
        raise ValueError("Inconsistent candidate screen")
    approved = [c for c in proposed if audit[c["case_id"]]["review"] == "0"][:60]
    if len(approved) != 60:
        raise ValueError("Too few independent methods")
    original = [c for c in source if c["language"] == "java"]
    if original not in (approved, proposed[:60]):
        raise ValueError("Wrong upstream snapshot")
    old = {x["case_id"] for x in proposed[:60]}
    new = {x["case_id"] for x in approved}
    diff = {"remove": sorted(old - new), "add": sorted(new - old)}
    if len(diff["add"]) != 12:
        raise ValueError("Unexpected change in overlap")
    items = iter(approved)
    source = [next(items) if c["language"] == "java" else c for c in source]
    path.write_text(
        "".join(json.dumps(c, ensure_ascii=False) + "\n" for c in source),
        encoding="utf-8",
    )
    (DATA / "candidates/replacement.json").write_text(
        json.dumps(diff, indent=2) + "\n", encoding="utf-8"
    )
    with Path("results/external-java.csv").open("w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=next(iter(audit.values())).keys())
        writer.writeheader()
        for row in approved:
            writer.writerow(audit[row["case_id"]])
    print("Java", len(original), "replaced", len(new - old))


if __name__ == "__main__":
    select()
