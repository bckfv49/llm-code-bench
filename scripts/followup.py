"""Resume the published cloud run on the filtered release, with a shared USD 2 ceiling."""

import json
from pathlib import Path
import sqlite3
import sys
from concurrent.futures import ThreadPoolExecutor
from contextlib import closing
from scripts.benchmark import corpus
from scripts.cloud import PROVIDERS, run_cases, verify
from scripts.start import CAP, reserve_for

MODELS = {
    **PROVIDERS,
    "nano54": ("openai:gpt-5.4-nano", "OPENAI_API_KEY"),
    "luna": ("openai:gpt-6-luna", "OPENAI_API_KEY"),
}
# The runner with GigaChat uses its own quota. Fees in nanodollars.
ALLOWANCE = {"gpt": 35_000_000, "nano54": 375_000_000, "luna": 225_000_000}
MARGIN = 10_000_000  # includes the prior 1,079,500 nanodollars reserved on 404


def reserved(ledger):
    if not ledger.is_file():
        raise ValueError("Missing original GPT ledger")
    with closing(sqlite3.connect(ledger.as_uri() + "?mode=ro", uri=True)) as db:
        db.execute("PRAGMA trusted_schema=OFF")
        used, blocked, count = db.execute(
            "SELECT SUM(reserved),MAX(blocked),COUNT(*) FROM requests"
        ).fetchone()
    if blocked or not used or count < 500:
        raise ValueError("Unconfirmed original budget")
    return used


def keep_unchanged(path, model, bank, changes, out):
    saved = list(map(json.loads, path.read_text(encoding="utf-8").splitlines()))
    ids = {c.case_id for c in bank}
    before = (ids - set(changes["add"])) | set(changes["remove"])
    if (
        len(saved) != len(before)
        or {r["case_id"] for r in saved} != before
        or any(r["model"] != model for r in saved)
    ):
        raise ValueError("Unexpected original case set")
    retained = [r for r in saved if r["case_id"] in ids]
    if len(retained) != 488:
        raise ValueError("Expected 488 retained cases")
    out.write_text(
        "".join(json.dumps(r, ensure_ascii=False) + "\n" for r in retained),
        encoding="utf-8",
    )
    verify(out, model, [c for c in bank if c.case_id not in changes["add"]])


def main(key):
    model, secret = MODELS[key]
    source = Path("initial")
    out = Path("runs") / (key + ".jsonl")
    out.parent.mkdir(exist_ok=True)
    cases = corpus()
    diff = json.loads(Path("data/candidates/replacement.json").read_text())
    needed = (
        [c for c in cases if c.case_id in diff["add"]] if key in PROVIDERS else cases
    )
    if key in ALLOWANCE:
        used = reserved((source / "gpt.sqlite").resolve())
        if used + sum(ALLOWANCE.values()) + MARGIN > CAP:
            raise SystemExit("Combined run budget check failed. No new requests.")
        if sum(reserve_for(c, model) for c in needed) > ALLOWANCE[key]:
            raise SystemExit("Not enough remaining budget")
    if key in PROVIDERS:
        retained = Path("runs") / ("unchanged-" + key + ".jsonl")
        keep_unchanged(source / out.name, model, cases, diff, retained)
        answers = out.with_name("new-" + out.name)
        run_cases(key, model, secret, needed, answers, ALLOWANCE.get(key))
        out.write_bytes(retained.read_bytes() + answers.read_bytes())
    else:
        # Each worker appends to its own checkpoint and reserves funds in the same SQLite transaction log.
        ledger = out.with_suffix(".sqlite")
        parts = [out.with_name(f"{key}-part-{i}.jsonl") for i in range(3)]
        with ThreadPoolExecutor(max_workers=3) as pool:
            jobs = [
                pool.submit(
                    run_cases,
                    key,
                    model,
                    secret,
                    cases[i::3],
                    p,
                    ALLOWANCE[key],
                    ledger,
                )
                for i, p in enumerate(parts)
            ]
            for job in jobs:
                job.result()
        out.write_bytes(b"".join(p.read_bytes() for p in parts))
    verify(out, model, cases)


if __name__ == "__main__":
    main(sys.argv[1])
