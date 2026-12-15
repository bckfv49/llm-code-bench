"""Produce a report from stored predictions, with no paid requests."""

from collections import defaultdict
from pathlib import Path
from statistics import mean
import json
import sys
from scripts.benchmark import corpus
from scripts.regrade import assessed
from scripts.metrics import METRICS, TASKS, common_issues, summary, intervals


def number(x):
    return f"{x:.4f}".replace(".", ",")


def read_groups(paths, cases):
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
                raise ValueError(f"Дубль, несовпадение или ошибка запроса {key}")
            r = assessed(cases[key], r)
            groups[task][model][key] = r
            totals[model].append(r)
    if len(modes) > 1:
        raise ValueError("Разные протоколы")
    if not groups:
        raise ValueError("Нет ответов для сравнения")
    return groups, totals, modes == {False}


def report(paths, dest):
    cases = {c.case_id: c for c in corpus()}
    groups, totals, archived = read_groups(paths, cases)
    values = summary(groups)
    pairs = intervals(groups)
    out = [
        "# Сравнение моделей по метрикам задания",
        "",
        "У каждого модуля свои показатели. Одна строка содержит результаты одной модели. Метрики приведены по шкале от 0 до 1. Время указано в миллисекундах.",
        "",
    ]
    if archived:
        out += ["Архивная выборка. Условия запуска могли различаться.", ""]
    for task, pool in sorted(groups.items()):
        keys = METRICS[task]
        out += [
            f"## {task} · {TASKS[task]}",
            "",
            "| Модель | Ответы | "
            + " | ".join(keys.values())
            + " | Среднее время, мс |",
            "|---|---:|" + "---:|" * len(keys) + "---:|",
        ]
        ids = set.union(*(set(rows) for rows in pool.values()))
        for model in sorted(
            pool, key=lambda m: (-values[task][m][next(iter(keys))], m)
        ):
            rows = pool[model]
            scores = " | ".join(number(values[task][model][k]) for k in keys)
            out.append(
                f"| {model} | {len(rows)}/{len(ids)} | {scores} | {mean(r['latency_ms'] for r in rows.values()):.1f} |"
            )
        out.append("")
        if task == "T2":
            out += [
                "Precision и Recall усреднены по заданиям. Для классификации сначала считается F1 для каждого класса CWE, затем среднее по классам. Причины дефектов сохранены в ответах для разбора.",
                "",
            ]
        if task == "T3":
            from src.similarity import similarity
            from src.tasks.task3_refactor import extract_code

            out += [
                "Зачёт требует прохождения тестов и уменьшения числа строк или числа узлов AST. CodeBLEU и расстояние редактирования дерева рассчитаны отдельно по разбираемым решениям.",
                "",
                "| Модель | Тесты | Зачёт | CodeBLEU | Tree Edit Distance | Сравнено |",
                "|---|---:|---:|---:|---:|---:|",
            ]
            for model, rows in sorted(pool.items()):
                extras = [
                    similarity(
                        cases[k].expected["reference_solution"],
                        extract_code(r["raw_output"]),
                    )
                    for k, r in rows.items()
                ]
                extras = [e for e in extras if e]

                def avg(k):
                    return number(mean(e[k] for e in extras)) if extras else "н/д"

                out.append(
                    f"| {model} | {sum(int(r['metrics']['tests_pass']) for r in rows.values())} | {sum(r['passed'] for r in rows.values())} | {avg('codebleu')} | {avg('ast_ted')} | {len(extras)}/{len(rows)} |"
                )
            out.append("")
        if task == "T4":
            out += [
                "Для каждого примера делим число найденных затронутых файлов на число затронутых файлов в эталоне. Затем берём среднее по примерам. Лишние названия файлов не уменьшают Recall. Полностью записанный список файлов учитывается и при обрыве графа.",
                "",
            ]
            import re

            out += [
                "| Модель | Названы все файлы проекта | Полный список и оборванный граф |",
                "|---|---:|---:|",
            ]
            for model, rows in sorted(pool.items()):
                listed = partial = 0
                for cid, row in rows.items():
                    project = set(
                        re.findall(
                            r"^# (\w+\.py)$", cases[cid].metadata["snippet"], re.M
                        )
                    )
                    listed += int(
                        bool(project) and set(row["parsed"]["files"]) == project
                    )
                    partial += int(bool(row["parsed"].get("partial_graph")))
                out.append(
                    f"| {model} | {listed}/{len(rows)} | {partial}/{len(rows)} |"
                )
            out.append("")
        if task == "T5":
            out += [
                "ROUGE-L сравнивает раздел SUMMARY с эталоном. Разметка Markdown и переносы между полями допустимы. Оценки времени и памяти сохранены для сопоставления с эталоном. Бинарный порог отсутствует.",
                "",
            ]
        task_pairs = [p for p in pairs if p["task"] == task]
        if task_pairs:
            out += [
                "### Парный bootstrap",
                "",
                "Сравниваем A − B на одних и тех же заданиях. Для каждого показателя выполнено 5 000 повторов с возвращением. Интервал от 2,5-го до 97,5-го процентиля приведён без поправки за множественные сравнения. Если он содержит ноль, различие не подтверждено. Повторяющиеся шаблоны могут сужать интервал.",
                "",
                "| Метрика | A | B | Общих заданий | Разность | 95% интервал |",
                "|---|---|---|---:|---:|---:|",
            ]
            for d in task_pairs:
                out.append(
                    f"| {keys[d['key']]} | {d['a']} | {d['b']} | {d['n']} | {number(d['delta'])} | [{number(d['low'])}, {number(d['high'])}] |"
                )
            out.append("")
    out += [
        "## Общие ошибки",
        "",
        "Отмечены конкретные расхождения с эталоном у всех сравниваемых моделей модуля. Один пример может входить в несколько категорий. Расхождение в написании ответа также может повлиять на результат.",
        "",
    ]
    issues = list(common_issues(groups, cases))
    if not issues:
        out += ["Общих расхождений на доступных записях не найдено.", ""]
    for task, label, keys, n, categories in issues:
        out += [
            f"### {task} · {label} · {len(keys)} из {n}",
            "",
            ", ".join(f"{k} ({v})" for k, v in categories.most_common()),
            "",
            ", ".join(keys),
            "",
        ]
    out += [
        "## Токены и расходы",
        "",
        "Ставки приведены в USD за 1 млн токенов. У GigaChat показан сценарий бесплатной квоты при её наличии. Фактический тариф аккаунта неизвестен. Для локальных моделей стоимость оборудования не учитывается. Задержка Qwen включает обработку группы заданий и несопоставима с временем одного запроса к API.",
        "",
        "| Модель | Ответы | Вход | Выход | USD за млн, вход / выход / кеш | USD по токенам |",
        "|---|---:|---:|---:|---|---:|",
    ]
    for name, rows in sorted(totals.items()):

        def tokens(key):
            counts = [(r.get("usage") or {}).get(key) for r in rows]
            return "н/д" if None in counts else sum(counts)

        rate = price = "н/д"
        if all(r.get("billing") for r in rows):
            rate = ", ".join(
                sorted({" / ".join(map(str, r["billing"]["rates"])) for r in rows})
            )
            price = f"{sum(r['billing']['usd'] for r in rows):.7f}"
        elif name.startswith("gigachat:"):
            rate = price = "0 в квоте"
        elif "Qwen" in name:
            rate = price = "Локально"
        out.append(
            f"| {name} | {len(rows)} | {tokens('prompt_tokens')} | {tokens('completion_tokens')} | {rate} | {price} |"
        )
    dest.parent.mkdir(parents=True, exist_ok=True)
    dest.write_text("\n".join(out) + "\n", encoding="utf-8")
    from scripts.dashboard import render

    render(
        groups, dest.with_suffix(".html"), archived, cases, values=values, pairs=pairs
    )
    print(dest)


if __name__ == "__main__":
    report([Path(p) for p in sys.argv[2:]], Path(sys.argv[1]))
