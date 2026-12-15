"""Find similar code and create a blank review form. No network or execution."""

import argparse
import csv
import json
from pathlib import Path
import random

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.neighbors import NearestNeighbors
from scripts.benchmark import corpus


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--reference", type=Path, help="JSONL with 'id' and 'snippet' fields"
    )
    parser.add_argument("--out", type=Path, default=Path("results"))
    args = parser.parse_args()
    args.out.mkdir(parents=True, exist_ok=True)
    cases = corpus()
    snippets = [c.metadata["snippet"] for c in cases]
    extra = []
    if args.reference:
        extra = [
            json.loads(line)
            for line in args.reference.read_text(encoding="utf-8").splitlines()
        ]
        if not extra:
            parser.error("Пустая внешняя выборка")
    texts = snippets + [item["snippet"] for item in extra]
    X = TfidfVectorizer(
        analyzer="char", ngram_range=(3, 5), lowercase=False
    ).fit_transform(texts)
    emb = X
    n = len(cases)
    if extra:
        nn = NearestNeighbors(metric="cosine", n_neighbors=1).fit(emb[n:])
        distances, indices = nn.kneighbors(emb[:n])
        ids = [item["id"] for item in extra]
    else:
        nn = NearestNeighbors(metric="cosine", n_neighbors=1).fit(emb)
        distances, indices = nn.kneighbors()
        ids = [c.case_id for c in cases]
    matches = []
    for c, dist, idx in zip(cases, distances, indices):
        sim = 1 - float(dist[0])
        matches.append((c.case_id, ids[idx[0]], round(sim, 5), int(sim >= 0.95)))
    with (args.out / ("external.csv" if extra else "neighbors.csv")).open(
        "w", encoding="utf-8-sig", newline=""
    ) as f:
        writer = csv.writer(f, lineterminator="\n")
        writer.writerow(["case_id", "neighbor", "cosine", "review"])
        writer.writerows(sorted(matches, key=lambda r: -r[2]))
    print(len(matches), "cases,", sum(m[-1] for m in matches), "flagged")
    rng = random.Random(42)
    sample = [
        c
        for task in ("T1", "T2", "T3", "T4", "T5")
        for c in rng.sample([c for c in cases if c.task == task], 20)
    ]
    review_form(args.out / "review100.csv", sample)
    review_form(args.out / "first100.csv", cases[:100])


def review_form(form, selected):
    if not form.exists():
        with form.open("x", encoding="utf-8-sig", newline="") as f:
            writer = csv.writer(f, lineterminator="\n")
            writer.writerow(
                [
                    "case_id",
                    "task",
                    "language",
                    "prompt",
                    "context",
                    "expected",
                    "reviewer",
                    "date",
                    "verdict",
                    "comment",
                ]
            )
            for c in selected:
                from src.evaluator import PROMPT_BUILDERS

                writer.writerow(
                    [
                        c.case_id,
                        c.task,
                        c.language,
                        "\n".join(
                            line.rstrip()
                            for line in PROMPT_BUILDERS[c.task](c).split("\n")
                        ),
                        json.dumps(c.metadata, ensure_ascii=False),
                        json.dumps(c.expected, ensure_ascii=False),
                        "",
                        "",
                        "",
                        "",
                    ]
                )


if __name__ == "__main__":
    main()
