"""Per-task scores, matched bootstrap and common failures."""

from collections import Counter, defaultdict
from itertools import combinations
from pathlib import Path
from statistics import mean
import json
import random
import sys
from scripts.benchmark import corpus
from src.evaluator import macro_f1


def paired(a, b):
    ids = sorted(a.keys() & b.keys())
    if not ids:
        return None
    diff = [int(a[k]["passed"]) - int(b[k]["passed"]) for k in ids]
    rng = random.Random(42)
    dist = sorted(sum(rng.choices(diff, k=len(ids))) / len(ids) for _ in range(5000))
    return len(ids), mean(diff), dist[125], dist[4874]


def report(paths, dest):
    cases = {c.case_id: c for c in corpus()}
    groups = defaultdict(lambda: defaultdict(dict))
    totals = defaultdict(list)
    modes = set()
    for path in paths:
        for line in path.read_text(encoding="utf-8").splitlines():
            r = json.loads(line)
            if r.get("baseline"):
                continue
            modes.add("fingerprint" in r)
            task, model, key = r["task"], r["model"], r["case_id"]
            if key in groups[task][model] or cases[key].task != task or r.get("error"):
                raise ValueError(f"Дубль, несовпадение или ошибка запроса: {key}")
            if r.get("fingerprint"):
                from scripts.benchmark import fingerprint

                if r["fingerprint"] != fingerprint(cases[key]):
                    raise ValueError("Изменён кейс " + key)
            if task in ("T1", "T2", "T4", "T5"):
                from src.evaluator import SCORERS
                from src.schema import Prediction

                score = SCORERS[task](
                    cases[key],
                    Prediction(
                        case_id=key, model_name=model, raw_output=r["raw_output"]
                    ),
                )
                r.update(metrics=score.metrics, passed=score.passed)
            if r.get("pending") or not isinstance(r.get("passed"), bool):
                raise ValueError(f"Сначала завершите проверку {key} в Docker.")
            groups[task][model][key] = r
            totals[model].append(r)
    if len(modes) > 1:
        raise ValueError("Не смешивайте архивный и новый протоколы.")
    out = [
        "# Сравнение моделей",
        "",
        "Сводка по отдельным модулям. Доля успехов учитывает все ответы, включая неверный формат.",
        "Пары сравниваются только по общим ID. Парный bootstrap, 5 000 выборок, 95% интервал в процентных пунктах. Малые выборки и связанные примеры ограничивают выводы.",
        "",
    ]
    if modes == {False}:
        out += [
            "Архивный пилот. У GigaChat и Qwen различались шаблоны диалога, параметры генерации и оборудование. Интервалы показывают разброс по примерам, а не превосходство при равных условиях.",
            "",
        ]
    out += [
        "В T1 заново проверяем сохранённые ответы. Для успеха нужны и верный тип, и точное исправление. Прежняя оценка допускала совпадение структуры или только типа для неоднозначных задач.",
        "",
    ]
    for task, models in sorted(groups.items()):
        out += [
            f"## {task}",
            "",
            "| Модель | Пройдено | Доля | Среднее, мс |",
            "|---|---:|---:|---:|",
        ]
        for name, rows in sorted(
            models.items(), key=lambda x: -mean(r["passed"] for r in x[1].values())
        ):
            n = sum(r["passed"] for r in rows.values())
            out.append(
                f"| {name} | {n}/{len(rows)} | {n / len(rows):.1%} | {mean(r['latency_ms'] for r in rows.values()):.0f} |"
            )
        out.append("")
        for name, rows in models.items():
            metrics = defaultdict(list)
            for r in rows.values():
                for k, v in r["metrics"].items():
                    metrics[k].append(v)
            if task == "T1":
                for language in sorted({cases[k].language for k in rows}):
                    subset = [
                        r["passed"]
                        for k, r in rows.items()
                        if cases[k].language == language
                    ]
                    out.extend(
                        [f"{name} · {language} · {sum(subset)}/{len(subset)}", ""]
                    )
            if task == "T3":
                from src.similarity import similarity
                from src.tasks.task3_refactor import extract_code

                for key, r in rows.items():
                    extra = similarity(
                        cases[key].expected["reference_solution"],
                        extract_code(r["raw_output"]),
                    )
                    for k, v in extra.items():
                        metrics[k].append(v)
                out += [
                    f"CodeBLEU и расстояние между деревьями AST рассчитаны для {len(metrics.get('ast_ted', []))} из {len(rows)} ответов {name}.",
                    "",
                ]
            if task == "T2":
                from src.evaluator import score_t2
                from src.schema import Prediction

                labels = [
                    score_t2(
                        cases[k],
                        Prediction(
                            case_id=k, model_name=name, raw_output=r["raw_output"]
                        ),
                    ).labels
                    for k, r in rows.items()
                ]
                metrics["cwe_macro_f1"] = [
                    macro_f1([(p["gold"], p["pred"]) for p in labels if p])
                ]
            out += [
                f"**{name}** · "
                + ", ".join(f"{k} {mean(v):.3f}" for k, v in sorted(metrics.items())),
                "",
            ]
        for a, b in combinations(sorted(models), 2):
            info = paired(models[a], models[b])
            if info:
                n, d, lo, hi = info
                verdict = (
                    "интервал включает ноль"
                    if lo <= 0 <= hi
                    else "интервал исключает ноль"
                )
                out += [
                    f"{a} минус {b}, n={n} · {d * 100:+.1f} п.п., 95% ДИ [{lo * 100:+.1f}, {hi * 100:+.1f}], {verdict}.",
                    "",
                ]
        if len(models) > 1:
            common = set.intersection(*(set(rows) for rows in models.values()))
            failed = sorted(
                k for k in common if all(not m[k]["passed"] for m in models.values())
            )
            cats = Counter(
                cases[k].metadata.get("pattern")
                or cases[k].expected.get("error_type")
                or cases[k].metadata.get("domain", "прочие")
                for k in failed
            )
            out += [
                f"Общие провалы на пересечении выборок · {len(failed)} из {len(common)}.",
                ", ".join(f"{k} ({v})" for k, v in cats.most_common()),
                ", ".join(failed),
                "",
            ]
    out += [
        "## Токены и расходы",
        "",
        "Только фактический объём измеренной выборки. Пропущенные тарифы или токены обозначены как н/д.",
        "",
    ]
    for name, rows in totals.items():
        usage = [r.get("usage") or {} for r in rows]
        tokens = "н/д"
        if all(
            u.get("prompt_tokens") is not None
            and u.get("completion_tokens") is not None
            for u in usage
        ):
            tokens = f"{sum(u['prompt_tokens'] for u in usage)} входных и {sum(u['completion_tokens'] for u in usage)} выходных"
        price = "н/д"
        if all(r.get("billing") for r in rows):
            rates = sorted({str(r["billing"]["rates"]) for r in rows})
            price = f"USD {sum(r['billing']['usd'] for r in rows):.6f}, за млн токенов [вход, выход, при наличии кеш] {', '.join(rates)}"
        out += [f"- {name} · {len(rows)} ответов, токены {tokens}, стоимость {price}."]
    dest.parent.mkdir(parents=True, exist_ok=True)
    dest.write_text("\n".join(out) + "\n", encoding="utf-8")
    from scripts.dashboard import render

    render(groups, dest.with_suffix(".html"), modes == {False}, cases)
    print(dest)


if __name__ == "__main__":
    report([Path(p) for p in sys.argv[2:]], Path(sys.argv[1]))
