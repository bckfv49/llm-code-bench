"""Rebuild the six-model report and a queryable database without network access."""

import argparse
import json
import sqlite3
from contextlib import closing
from pathlib import Path
from scripts.benchmark import corpus, fingerprint, PROMPT_BUILDERS, SYSTEM
from scripts.cloud import verify
from scripts.followup import MODELS
from scripts.finalize import panel
from scripts.metrics import summary
from scripts.regrade import assessed
from collections import defaultdict
from src.evaluator import SCORERS
from src.schema import Prediction

MODEL_IDS = {k: v[0] for k, v in MODELS.items()} | {
    "qwen05": "Qwen2.5-Coder-0.5B-Instruct-Q4_K_M",
    "qwen15": "Qwen2.5-Coder-1.5B-Instruct-Q4_K_M",
}
ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "results/final"


def encode(x):
    return json.dumps(x, ensure_ascii=False, allow_nan=False)


def records(paths, cases, replay=False):
    bank = {c.case_id: c for c in cases}
    for path in paths:
        model = MODEL_IDS[path.stem]
        verify(path, model, cases)
        weights = set()
        for line in path.read_text(encoding="utf-8").splitlines():
            r = json.loads(line)
            case = bank[r["case_id"]]
            if r.get("pending") or r["language"] != case.language:
                raise ValueError(f"Unverified answer {model} {case.case_id}")
            checked = assessed(case, r)
            if any(checked[k] != r[k] for k in ("metrics", "passed", "parsed")):
                raise ValueError(f"Score drift {model} {case.case_id}")
            if replay and case.task == "T3":
                p = Prediction(
                    case_id=case.case_id, model_name=model, raw_output=r["raw_output"]
                )
                score = SCORERS[case.task](case, p)
                if score.passed != r["passed"] or score.metrics != r["metrics"]:
                    raise ValueError(
                        f"Docker replay differs for {model} {case.case_id}"
                    )
            weights.add(r.get("weights_sha256"))
            yield r
        if len(weights) != 1 or ("Qwen" in model and None in weights):
            raise ValueError(f"Inconsistent weights {model}")


def database(rows, cases, dest):
    dest.parent.mkdir(parents=True, exist_ok=True)
    temp = dest.with_suffix(".tmp")
    temp.unlink(missing_ok=True)
    with closing(sqlite3.connect(temp)) as db, db:
        db.executescript((ROOT / "data/schema.sql").read_text(encoding="utf-8"))
        for c in cases:
            db.execute(
                "INSERT INTO cases VALUES(?,?,?,?,?,?,?,?)",
                (
                    c.case_id,
                    c.task,
                    c.language,
                    fingerprint(c),
                    SYSTEM,
                    PROMPT_BUILDERS[c.task](c),
                    encode(c.expected),
                    encode(c.metadata),
                ),
            )
        groups = defaultdict(lambda: defaultdict(dict))
        for r in rows:
            groups[r["task"]][r["model"]][r["case_id"]] = r
            usage = r.get("usage") or {}
            db.execute(
                "INSERT INTO answers VALUES(?,?,?,?,?,?,?,?,?,?)",
                (
                    r["case_id"],
                    r["model"],
                    r["actual_model"],
                    r["raw_output"],
                    r["passed"],
                    r["latency_ms"],
                    encode(r["metrics"]),
                    usage.get("prompt_tokens"),
                    usage.get("completion_tokens"),
                    (r.get("billing") or {}).get("usd"),
                ),
            )
        for task, pool in summary(groups).items():
            for model, metrics in pool.items():
                db.execute(
                    "INSERT INTO module_metrics VALUES(?,?,?)",
                    (task, model, encode(metrics)),
                )
        if db.execute("PRAGMA foreign_key_check").fetchall() or db.execute(
            "PRAGMA integrity_check"
        ).fetchone() != ("ok",):
            raise ValueError("Database check failed")
        print(
            "cases, responses, models",
            db.execute(
                "SELECT count(DISTINCT case_id), count(*), count(DISTINCT model) FROM answers"
            ).fetchone(),
        )
        for row in db.execute(
            "SELECT model, sum(answered) FROM scores GROUP BY model ORDER BY model"
        ):
            print(*row)
    temp.replace(dest)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", type=Path, default=OUT)
    parser.add_argument("--out", type=Path, default=ROOT / "runs/release")
    parser.add_argument(
        "--replay", action="store_true", help="Verify all T3 records again in Docker"
    )
    args = parser.parse_args()
    if args.replay:
        from scripts.cloud import preflight

        preflight()
    paths = [args.source / (k + ".jsonl") for k in MODEL_IDS]
    cases = corpus()
    if len(cases) != 500:
        raise ValueError("Requires the 500-case release")
    database(records(paths, cases, args.replay), cases, args.out / "benchmark.sqlite")
    panel(paths, args.out / "leaderboard.md", cases)


if __name__ == "__main__":
    main()
