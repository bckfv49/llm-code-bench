"""Merge scored local checkpoints with the Qwen completion shards, by task ID."""

import argparse
import json
from pathlib import Path
from scripts.release import MODEL_IDS, records
from scripts.regrade import assessed
from scripts.benchmark import corpus
from scripts.cloud import verify


def combine(local, parts, dest):
    cases = corpus()
    ids = {c.case_id for c in cases}
    new = set(json.loads(Path("data/candidates/replacement.json").read_text())["add"])
    dest.mkdir(parents=True, exist_ok=True)
    for size, key in [("0.5B", "qwen05"), ("1.5B", "qwen15")]:
        remote = {
            c.case_id
            for c in cases
            if c.task == "T4"
            or (
                c.case_id in new
                if size == "0.5B"
                else (c.task == "T5" or c.task == "T1" and c.language != "python")
            )
        }
        rows = {}
        source = local / f"scored-{size}.jsonl"
        for path in [source, *sorted(parts.glob(f"qwen-{size}-*.jsonl"))]:
            for line in path.read_text(encoding="utf-8").splitlines():
                r = json.loads(line)
                cid = r["case_id"]
                if path == source and cid not in ids - remote:
                    continue
                if cid in rows or path != source and cid not in remote:
                    raise ValueError(f"Unexpected or duplicate entry {cid}")
                rows[cid] = r
        missing = ids - set(rows)
        if missing:
            raise ValueError(f"{size} missing {len(missing)} IDs {sorted(missing)}")
        path = dest / f"{key}.jsonl"
        path.write_text(
            "".join(
                json.dumps(
                    assessed(c, rows[c.case_id]),
                    ensure_ascii=False,
                    separators=(",", ":"),
                )
                + "\n"
                for c in cases
            ),
            encoding="utf-8",
        )
        verify(path, MODEL_IDS[key], cases)
        print(
            size,
            len(ids) - len(remote),
            len(remote),
            sum(1 for _ in records([path], cases)),
        )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("local", "parts", "dest"):
        parser.add_argument(name, type=Path)
    args = parser.parse_args()
    combine(args.local, args.parts, args.dest)
