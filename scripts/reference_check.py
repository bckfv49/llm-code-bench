"""External retrieval by hashed code token trigrams. Code is never run."""

import csv, hashlib, sys
from pathlib import Path
import numpy as np
import duckdb
from sklearn.feature_extraction.text import HashingVectorizer
from scripts.benchmark import corpus

DIGEST = {
    "java": "3d54586c650eb9d26ac31864e9e82bc7376f7c988eca5ae61a5c464a17541c12",
    "cpp": "36403bfcf7933eb40fcdadd543bfece26d18c52a4f1960a96550aa6b15708c03",
    "python": "ad9e3a4ab10c2c1d8926d2b26ca2bfcc3aadda1477ba29a933391f93806b9fed",
}


def main():
    path = Path(sys.argv[1])
    language = sys.argv[2] if len(sys.argv) > 2 else "python"
    with path.open("rb") as f:
        if hashlib.file_digest(f, "sha256").hexdigest() != DIGEST[language]:
            raise ValueError("Reference checksum mismatch")
    db = duckdb.connect(config={"threads": 1, "memory_limit": "400MB"})
    cursor = db.execute(
        "select 'POJ-104',label,id,code from read_parquet(?)"
        if language == "cpp"
        else "select repository_name,func_path_in_repository,func_name,func_code_string from read_parquet(?)",
        [str(path)],
    )
    cases = [c for c in corpus() if c.language == language]
    if len(sys.argv) > 3:
        from src.tasks.task1_lint import load_cases

        cases = list(load_cases(sys.argv[3]))
        if not cases or not all(c.language == language for c in cases):
            raise ValueError("language")
    encoder = HashingVectorizer(
        token_pattern=r"\w+|[^\w\s]",
        ngram_range=(3, 3),
        n_features=2**20,
        alternate_sign=False,
        lowercase=False,
        dtype=np.float32,
        binary=True,
    )
    queries = encoder.transform([c.metadata["snippet"] for c in cases])
    best = np.full(len(cases), -1.0)
    matches = [None] * len(cases)
    count = 0
    while batch := cursor.fetchmany(4000):
        refs = encoder.transform([row[3] or "" for row in batch])
        sim = (queries @ refs.T).toarray()
        indices = sim.argmax(axis=1)
        for i, j in enumerate(indices):
            if sim[i, j] > best[i]:
                best[i] = sim[i, j]
                matches[i] = batch[j][:3]
        count += len(batch)
        if count % 40000 == 0:
            print(count, best.max(), flush=True)
    with Path(
        sys.argv[4]
        if len(sys.argv) > 4
        else "results/external.csv"
        if language == "python"
        else "results/external-" + language + ".csv"
    ).open("w", encoding="utf-8", newline="") as out:
        table = csv.writer(out)
        table.writerow(
            ["id", "cosine", "repository", "path", "function", "candidates", "review"]
        )
        for c, score, items in zip(cases, best, matches):
            table.writerow(
                [c.case_id, round(score, 6), *items, count, int(score >= 0.95)]
            )
    print(
        "cases",
        len(cases),
        "external",
        count,
        "max",
        best.max(),
        "flagged",
        sum(best >= 0.95),
    )


if __name__ == "__main__":
    main()
