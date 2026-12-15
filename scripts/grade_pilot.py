"""Resume the functional evaluation of local predictions, without new model calls."""

import argparse, json
from pathlib import Path
from src.schema import Prediction
from src.evaluator import SCORERS
from scripts.cloud import preflight
from scripts.benchmark import corpus, fingerprint


def grade(path, dest):
    lookup = {c.case_id: c for c in corpus()}
    seen = {}
    if dest.exists():
        for line in dest.read_text(encoding="utf-8").splitlines():
            r = json.loads(line)
            if r.get("pending") or (
                r["task"] == "T3" and not isinstance(r.get("passed"), bool)
            ):
                raise ValueError("Unscored row in completed results")
            seen[r["case_id"]] = r
    dest.parent.mkdir(exist_ok=True, parents=True)
    with dest.open("a", encoding="utf-8") as file:
        for line in path.read_text(encoding="utf-8").splitlines():
            r = json.loads(line)
            case = lookup[r["case_id"]]
            if (
                r["fingerprint"] != fingerprint(case)
                or not r["raw_output"].strip()
                or r.get("error")
            ):
                raise ValueError(case.case_id)
            if case.case_id in seen:
                old = seen[case.case_id]
                if any(
                    old[k] != r[k]
                    for k in ("model", "fingerprint", "raw_output", "weights_sha256")
                ):
                    raise ValueError("Changed run")
                continue
            pred = Prediction(
                case_id=case.case_id, model_name=r["model"], raw_output=r["raw_output"]
            )
            score = SCORERS[case.task](case, pred)
            r.update(
                parsed=pred.parsed,
                passed=score.passed,
                metrics=score.metrics,
                pending=False,
            )
            if case.task == "T3":
                r["verification"] = (
                    "docker" if pred.parsed.get("parseable") else "parse_error"
                )
            print(json.dumps(r, ensure_ascii=False), file=file, flush=True)
            seen[case.case_id] = r
    print(len(seen), "/", len(lookup))
    return len(seen)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("raw", type=Path)
    parser.add_argument("graded", type=Path)
    args = parser.parse_args()
    preflight()
    grade(args.raw, args.graded)
