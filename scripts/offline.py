"""Reproduce the full results or archived pilot without cloud calls or execution of the recorded code."""

from scripts.benchmark import ROOT, corpus
from scripts.report import report


def main():
    cases = corpus()
    print(
        f"Проверено {len(cases)} заданий. Повторная оценка сохранённых ответов…",
        flush=True,
    )
    inputs = [
        ROOT / "results" / p
        for p in ("predictions.jsonl", "pilot.jsonl", "pilot15.jsonl")
    ]
    submission = ROOT / "results" / "submission.jsonl"
    if submission.exists():
        inputs = [submission]
    elif (ROOT / "results/final").is_dir():
        from scripts.release import MODEL_IDS, records

        inputs = [ROOT / "results/final" / (key + ".jsonl") for key in MODEL_IDS]
        list(records(inputs, cases))
    report(inputs, ROOT / "runs" / "demo.md")
    print("Готово. Для T3 использованы сохранённые результаты тестов в Docker.")
    print("Отчёт находится в runs/demo.html. Запросов к моделям не было.")


if __name__ == "__main__":
    main()
