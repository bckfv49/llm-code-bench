"""Module-specific metrics. No weighted or binary cross-task score."""

from collections import Counter
from itertools import combinations
from statistics import mean
import random

from src.evaluator import macro_f1

METRICS = {
    "T1": {"exact_match": "Exact Match", "type_accuracy": "Classification Accuracy"},
    "T2": {
        "line_precision": "Precision строк",
        "line_recall": "Recall строк",
        "cwe_macro_f1": "Macro-F1 по CWE",
    },
    "T3": {"refactor": "Тесты и упрощение"},
    "T4": {"file_recall": "Recall файлов"},
    "T5": {"rouge_l": "ROUGE-L"},
}
TASKS = {
    "T1": "Исправление ошибок",
    "T2": "Поиск дефектов",
    "T3": "Рефакторинг",
    "T4": "Зависимости",
    "T5": "Объяснение алгоритмов",
}


def pair(row):
    truth = row["expected"]["cwe"]
    guess = row["parsed"].get("cwe") or "NONE"
    return truth, truth if row["metrics"]["cwe_accuracy"] else guess


def value(row, key):
    if key == "refactor":
        if type(row.get("passed")) is not bool:
            raise ValueError("Missing functional result")
        return float(row["passed"])
    return row["metrics"][key]


def aggregate(rows, key):
    if key == "cwe_macro_f1":
        return macro_f1([pair(r) for r in rows])
    return mean(value(r, key) for r in rows)


def summary(groups):
    return {
        t: {
            m: {key: aggregate(rows.values(), key) for key in METRICS[t]}
            for m, rows in pool.items()
        }
        for t, pool in groups.items()
    }


def draw_scores(rows, ids, draws, key):
    import numpy as np

    if key != "cwe_macro_f1":
        values = np.array([value(rows[i], key) for i in ids], dtype=float)
        return values[draws].mean(axis=1)
    # Recompute F1 on each draw, including only labels present on that draw.
    labels = [pair(rows[i]) for i in ids]
    totals = np.zeros(len(draws))
    counts = np.zeros(len(draws))
    for label in sorted({c for p in labels for c in p}):
        tp = np.array([a == b == label for a, b in labels])[draws].sum(axis=1)
        den = np.array([int(a == label) + int(b == label) for a, b in labels])[
            draws
        ].sum(axis=1)
        counts += den > 0
        totals += 2 * tp / np.maximum(den, 1)
    return totals / counts


def intervals(groups):
    """Paired bootstrap on common cases, same resampling indices for both models."""
    import numpy as np

    out = []
    for task, models in sorted(groups.items()):
        pools = {}
        for a, b in combinations(sorted(models), 2):
            ids = tuple(sorted(models[a].keys() & models[b].keys()))
            if ids:
                pools.setdefault(ids, []).append((a, b))
        for ids, pairs in pools.items():
            n = len(ids)
            rng = random.Random(42)
            draws = np.array(
                [rng.choices(range(n), k=n) for _ in range(5000)], dtype=np.int32
            )
            for key in METRICS[task]:
                scores = {}
                points = {}
                for name in sorted({m for names in pairs for m in names}):
                    scores[name] = draw_scores(models[name], ids, draws, key)
                    points[name] = aggregate([models[name][k] for k in ids], key)
                for a, b in pairs:
                    diffs = np.sort(scores[a] - scores[b])
                    out.append(
                        dict(
                            task=task,
                            key=key,
                            a=a,
                            b=b,
                            n=n,
                            delta=points[a] - points[b],
                            low=float(diffs[125]),
                            high=float(diffs[4874]),
                        )
                    )
    return out


def failure_types(task, row):
    """Factual omissions or mismatches per condition, never a new grading rule."""
    x = row["metrics"]
    if task == "T1":
        if not x["exact_match"]:
            yield "Правка отличается от эталона"
        if not x["type_accuracy"]:
            yield "Неверный тип ошибки"
    elif task == "T2":
        if x["line_recall"] < 1:
            yield "Пропущена строка с дефектом"
        if not x["cwe_accuracy"]:
            yield "Не совпала категория CWE"
    elif task == "T3":
        if not row["passed"]:
            yield "Не выполнено условие рефакторинга"
    elif task == "T4":
        if x["file_recall"] < 1:
            yield "Пропущен хотя бы один нужный файл"
    elif task == "T5":
        if not x["time_accuracy"]:
            yield "Оценка времени отличается от эталона"
        if not x["space_accuracy"]:
            yield "Оценка памяти отличается от эталона"


def common_issues(groups, cases):
    for task, pool in sorted(groups.items()):
        if len(pool) < 2:
            continue
        common = sorted(set.intersection(*(set(model) for model in pool.values())))
        issues = {}
        for cid in common:
            kinds = set.intersection(
                *(set(failure_types(task, model[cid])) for model in pool.values())
            )
            for kind in sorted(kinds):
                issues.setdefault(kind, []).append(cid)
        for label, ids in issues.items():

            def category(cid):
                c = cases[cid]
                return (
                    c.metadata.get("pattern")
                    or c.expected.get("error_type")
                    or c.expected.get("cwe")
                    or c.metadata.get("domain")
                    or c.language
                )

            categories = Counter(category(i) for i in ids)
            yield task, label, ids, len(common), categories
