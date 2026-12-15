"""Only rank models that completed exactly the same 500 cases."""

import argparse
import json
from itertools import combinations
from pathlib import Path
from statistics import mean
from collections import Counter
from scripts.cloud import verify, PROVIDERS
from scripts.benchmark import corpus
from scripts.report import paired, report


def panel(paths, dest, cases):
    result = {}
    for path in paths:
        raw = [
            json.loads(line) for line in path.read_text(encoding="utf-8").splitlines()
        ]
        model = raw[0]["model"]
        if model in result:
            raise ValueError(f"Дубль модели {model}")
        verify(path, model, cases)
        result[model] = {r["case_id"]: r for r in raw}
    report(paths, dest)
    out = [
        "",
        "## Итог на полном наборе",
        "",
        "Зачёт считается отдельно для каждого задания. Среднее по пяти модулям даёт им одинаковый вес. В общей доле каждое задание имеет один голос.",
        "",
        "| Модель | Пройдено | Доля | Среднее по модулям |",
        "|---|---:|---:|---:|",
    ]
    for m, rows in sorted(
        result.items(), key=lambda x: -sum(r["passed"] for r in x[1].values())
    ):
        n = sum(r["passed"] for r in rows.values())
        macro = mean(
            mean(r["passed"] for r in rows.values() if r["task"] == t)
            for t in sorted({c.task for c in cases})
        )
        out.append(f"| {m} | {n}/{len(rows)} | {n / len(rows):.2%} | {macro:.2%} |")
    out += [
        "",
        "### Парные различия",
        "",
        "Интервалы относятся к отдельным парам. Поправка за множественные сравнения не применялась. Повторяющиеся шаблоны могут занижать разброс.",
        "",
    ]
    for a, b in combinations(sorted(result), 2):
        n, d, lo, hi = paired(result[a], result[b])
        note = (
            "различие не подтверждено" if lo <= 0 <= hi else "интервал не содержит ноль"
        )
        out.append(
            f"- {a} − {b} · {d * 100:+.2f} п.п. · 95% ДИ [{lo * 100:+.2f}, {hi * 100:+.2f}] · {note}"
        )
    out += [
        "",
        "### Общие ошибки",
        "",
        "Подсчёт относится только к перечисленным моделям. Ошибка формата тоже может привести к незачёту.",
        "",
        "| Модуль и категория | Общих ошибок | Всего | Доля |",
        "|---|---:|---:|---:|",
    ]

    def label(c):
        return (
            c.task
            + " · "
            + (
                c.metadata.get("pattern")
                or c.expected.get("error_type")
                or c.expected.get("cwe")
                or c.metadata.get("domain")
                or c.language
            )
        )

    total = Counter(label(c) for c in cases)
    failed = Counter(
        label(c)
        for c in cases
        if all(not model[c.case_id]["passed"] for model in result.values())
    )
    for k, n in failed.most_common():
        out.append(f"| {k} | {n} | {total[k]} | {n / total[k]:.1%} |")
    if not failed:
        out.append("| Нет общих ошибок | 0 | " + str(len(cases)) + " | 0% |")
    if any(r.get("batch_size") for rows in result.values() for r in rows.values()):
        out += [
            "",
            "У локальных моделей измерено время от начала обработки группы до завершения каждого ответа. У облачных учитывается одиночный запрос. Эти времена нельзя ранжировать вместе.",
        ]
    dest.write_text(
        dest.read_text(encoding="utf-8") + "\n".join(out) + "\n", encoding="utf-8"
    )


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--top",
        nargs=4,
        type=Path,
        help="4 additional models selected independently before the run",
    )
    parser.add_argument("--input", type=Path, default=Path("runs"))
    args = parser.parse_args()
    cases = corpus()
    folder = args.input
    output = folder / "publish"
    output.mkdir(exist_ok=True, parents=True)
    cloud = [folder / (k + ".jsonl") for k in PROVIDERS]
    for path, (model, _) in zip(cloud, PROVIDERS.values()):
        verify(path, model, cases)
        (output / path.name).write_bytes(path.read_bytes())
    panel(cloud, output / "cloud.md", cases)
    local = [
        Path("results") / ("scored-" + size + ".jsonl") for size in ["0.5B", "1.5B"]
    ]
    if all(p.is_file() for p in local):
        panel([cloud[1], *local], output / "pilot.md", cases)
    if args.top:
        panel([*cloud, *args.top], output / "six.md", cases)


if __name__ == "__main__":
    main()
