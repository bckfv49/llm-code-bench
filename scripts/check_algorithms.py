"""Two independent deterministic examples per algorithm. Each case runs in Docker."""

import csv
from pathlib import Path
from uuid import uuid4
from scripts.benchmark import corpus
from src.sandbox import DockerSandbox
from scripts.cloud import preflight

EXAMPLES = [
    [(([-3, 4, -2, 7, -9],), 9), (([-5, -2, -8],), -2)],
    [(([3, 2, 2, 4, 8],), 3), (([1, 1, 1],), 1)],
    [(([1, 2, 2, 5], 2), 1), (([], 4), 0)],
    [(([8, 3, 7, -2],), [-2, 3, 7, 8]), (([],), [])],
    [(([4, 1, 4, 2, 4],), 4), (([0],), 0)],
    [(([3, 8, 2, 8, 3],), 2), (([-2],), -2)],
    [(([1, 1, 1], 2), 2), (([0, 0], 0), 3)],
    [(([3, 0, 1, 3],), 5), (([1, 2, 3],), 0)],
    [(([1, 8, 6, 2, 5, 4, 8, 3, 7],), 49), (([0, 0],), 0)],
    [(([2, 1, 2, 4, 3],), [4, 2, 4, None, None]), (([5, 5],), [None, None])],
    [(("abcabcbb",), 3), (("abba",), 2)],
    [(("ababa",), [0, 0, 1, 2, 3]), (("aaaa",), [0, 1, 2, 3])],
    [(([1, 2, 3, 4],), [24, 12, 8, 6]), (([1, 0, 3],), [0, 3, 0])],
    [(("kitten", "sitting"), 3), (("a", ""), 1)],
    [(("abcde", "ace"), 3), (("ab", "cd"), 0)],
    [(([2, 7, 11, 15], 9), (0, 1)), (([3, 3], 6), (0, 1))],
    [(([100, 4, 200, 1, 3, 2],), 4), (([2, 2, 2],), 1)],
    [(([2, 7, 9, 3, 1],), 12), (([-3, -7],), 0)],
    [(([7, 1, 5, 3, 6, 4],), 5), (([4, 2, 1],), 0)],
    [(([1, 7, 3, 6, 5, 6],), 3), (([1, 2, 3],), -1)],
    [
        (([[0, 1, 10], [9, 0, 2], [6, 9, 0]],), [[0, 1, 3], [8, 0, 2], [6, 7, 0]]),
        (([[0]],), [[0]]),
    ],
    [(([[1, 2], [3, 4]],), [[3, 1], [4, 2]]), (([[8]],), [[8]])],
    [(([1, 3, 2],), 1), (([1, 2, 3, 4],), 3)],
    [(("cbbd",), 2), (("aba",), 3)],
    [(([2, 0, 2, 1, 1, 0],), [0, 0, 1, 1, 2, 2]), (([2, 1],), [1, 2])],
]


def check(sandbox):
    cases = [c for c in corpus() if c.task == "T5"]
    records = []
    for i, (c, examples) in enumerate(zip(cases, EXAMPLES, strict=True), 1):
        assert c.case_id == f"T5-{i:03d}"
        marker = uuid4().hex
        tests = "\n".join(
            f"assert f(*{args!r}) == {expected!r}" for args, expected in examples
        )
        res = sandbox.run(
            c.metadata["snippet"] + "\n" + tests + "\nprint(" + repr(marker) + ")\n"
        )
        ok = res.ok and marker in res.stdout
        records.append([c.case_id, len(examples), ok])
        print(c.case_id, ok, flush=True)
    with Path("results/algorithm-checks.csv").open(
        "w", encoding="utf-8", newline=""
    ) as f:
        writer = csv.writer(f, lineterminator="\n")
        writer.writerow(["case_id", "assertions", "passed"])
        writer.writerows(records)
    if not all(r[-1] for r in records):
        raise RuntimeError("Algorithm check failed")


if __name__ == "__main__":
    preflight()
    check(DockerSandbox())
