"""Migrate saved answers to the assignment metrics without calling an API."""

from pathlib import Path
import argparse
import json
from scripts.benchmark import corpus, fingerprint
from src.evaluator import SCORERS
from src.schema import Prediction
from src.tasks.task3_refactor import code_metrics, extract_code, is_simpler


def assessed(case, row):
    if row.get("pending") or row.get("error"):
        raise ValueError(f"Unverified answer {case.case_id}")
    if row.get("fingerprint") and row["fingerprint"] != fingerprint(case):
        raise ValueError("Изменён пример " + case.case_id)
    if case.task != "T3":
        pred = Prediction(
            case_id=case.case_id, model_name=row["model"], raw_output=row["raw_output"]
        )
        score = SCORERS[case.task](case, pred)
        return dict(row, passed=None, metrics=score.metrics, parsed=pred.parsed)
    # A recorded test verdict can be reused only for the same program and case.
    checks = row["metrics"].get("tests_pass")
    if checks not in (0, 1):
        raise ValueError("Нет результата Docker " + case.case_id)
    before = code_metrics(case.metadata["snippet"])
    after = code_metrics(extract_code(row["raw_output"]))
    if checks and not after:
        raise ValueError("Несовместимый результат Docker " + case.case_id)
    passed = bool(checks and is_simpler(before, after))
    metrics = {"tests_pass": float(checks)}
    if checks:
        metrics.update(
            loc_reduction=(before["loc"] - after["loc"]) / before["loc"],
            ast_reduction=(before["ast_nodes"] - after["ast_nodes"])
            / before["ast_nodes"],
        )
    if case.metadata.get("difficulty") == "hard":
        metrics["pass_hard"] = float(passed)
    return dict(row, passed=passed, metrics=metrics)


def migrate(source, dest):
    bank = {c.case_id: c for c in corpus()}
    dest.mkdir(parents=True, exist_ok=True)
    for path in sorted(source.glob("*.jsonl")):
        target = dest / path.name
        if target.resolve() == path.resolve():
            raise ValueError("Use a separate output directory")
        rows = [
            json.loads(line) for line in path.read_text(encoding="utf-8").splitlines()
        ]
        with target.open("w", encoding="utf-8", newline="\n") as out:
            for r in rows:
                if r.get("baseline") or not r.get("fingerprint"):
                    raise ValueError("Expected recorded model answers")
                new = assessed(bank[r["case_id"]], r)
                print(
                    json.dumps(new, ensure_ascii=False, separators=(",", ":")), file=out
                )
        print(path.name, len(rows))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("dest", type=Path)
    args = parser.parse_args()
    migrate(args.source, args.dest)
