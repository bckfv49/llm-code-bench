"""Full benchmark. No API requests without --model."""

import argparse
import hashlib
import json
import os
from collections import Counter
from pathlib import Path
from dotenv import load_dotenv
from src.evaluator import run, PROMPT_BUILDERS
from src.harness import OpenAIClient, GigaChatClient, SYSTEM
from src.sandbox import docker_available
from src.tasks.task1_lint import load_cases
from scripts.validate_dataset import validate

ROOT = Path(__file__).resolve().parents[1]
load_dotenv(ROOT / ".env")
PATHS = sorted((ROOT / "data").glob("task*/samples.jsonl")) + [
    ROOT / "data/task1_lint/sources.jsonl"
]


def corpus():
    cases = []
    for path in PATHS:
        errors = validate(path)
        if errors:
            raise ValueError(errors[:4])
        cases.extend(load_cases(path))
    ids = {c.case_id for c in cases}
    snippets = {" ".join(c.metadata["snippet"].split()) for c in cases}
    if len(ids) != len(cases) or len(snippets) != len(cases) or len(cases) < 500:
        raise ValueError(
            f"{len(ids)} ids, {len(snippets)} normalized inputs for {len(cases)} cases"
        )
    return cases


def client(name):
    kind, _, model = name.partition(":")
    if kind == "gigachat":
        return GigaChatClient(model or os.getenv("GIGACHAT_MODEL", "GigaChat-2-Pro"))
    if kind == "openai" and os.getenv("OPENAI_API_KEY"):
        return OpenAIClient(model or os.getenv("OPENAI_MODEL", "gpt-5.4-mini"))
    if kind == "local" and os.getenv("LOCAL_LLM_BASE_URL"):
        model = model or os.getenv("LOCAL_LLM_MODEL")
        if not model:
            raise SystemExit("Укажите LOCAL_LLM_MODEL")
        return OpenAIClient(
            model, base_url=os.environ["LOCAL_LLM_BASE_URL"], name="local:" + model
        )
    raise SystemExit(f"Проверьте имя и ключ для {name} в .env")


def price(name, usage):
    if (
        not usage
        or usage.get("prompt_tokens") is None
        or usage.get("completion_tokens") is None
    ):
        return None
    rates = json.loads(os.getenv("RATES_USD", "{}")).get(name)
    if rates is None and name in (
        "openai:gpt-5.4-mini",
        "openai:gpt-5.4-mini-2026-03-17",
    ):
        rates = [0.75, 4.50, 0.075]
    if rates is None:
        rates = {
            "openai:gpt-5.4-nano": [0.20, 1.25, 0.02],
            "openai:gpt-6-luna": [0.10, 0.50, 0.01],
        }.get(name)
    if rates is None:
        return None
    cached = (usage.get("prompt_tokens_details") or {}).get("cached_tokens", 0) or 0
    inp = usage["prompt_tokens"]
    cost = (
        (inp - cached) * rates[0]
        + cached * (rates[2] if len(rates) > 2 else rates[0])
        + usage["completion_tokens"] * rates[1]
    ) / 1_000_000
    return dict(rates=rates, usd=cost)


def fingerprint(case):
    payload = [
        "strict-t1-v2",
        SYSTEM,
        PROMPT_BUILDERS[case.task](case),
        case.expected,
        case.metadata,
    ]
    return hashlib.sha256(json.dumps(payload, sort_keys=True).encode()).hexdigest()


def collect(cases, models, path, *, budget=None):
    done = {}
    if path.exists():
        for line in path.read_text(encoding="utf-8").splitlines():
            row = json.loads(line)
            done[row["model"], row["case_id"]] = row["fingerprint"]
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("a", encoding="utf-8") as out:
        for case in cases:
            digest = fingerprint(case)
            for model in models:
                key = (model.name, case.case_id)
                if key in done:
                    if done[key] != digest:
                        raise ValueError("Условия изменились. Укажите новый --out.")
                    continue
                if budget is not None:
                    budget.prepare(model, case)
                rows = []
                run([case], [model], rows)
                row = rows[0]
                if row["error"]:
                    if "CERTIFICATE_VERIFY_FAILED" in row["error"]:
                        raise SystemExit(
                            f"{model.name} — сертификат сервера не прошёл проверку. В START.bat выберите 6 для проверки без ключей."
                        )
                    raise SystemExit(
                        f"{model.name} {case.case_id}: {row['error']}. Повторите команду для продолжения."
                    )
                if not (row["raw_output"] or "").strip():
                    raise SystemExit(
                        f"{model.name} {case.case_id}: пустой ответ. Нужен повтор запроса."
                    )
                row.update(
                    usage=model.usage,
                    billing=price(model.name, model.usage),
                    fingerprint=digest,
                    language=case.language,
                    actual_model=getattr(model, "actual_model", model.name),
                )
                if budget is not None:
                    row["answer_limit"] = model.answer_limit
                print(json.dumps(row, ensure_ascii=False), file=out, flush=True)
                if budget is not None:
                    budget.check(row)
                done[key] = digest
                print(model.name, case.case_id, row["passed"] if case.task=="T3" else row["metrics"], flush=True)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--model", action="append", default=[])
    parser.add_argument(
        "--tasks",
        nargs="+",
        default=["T1", "T2", "T3", "T4", "T5"],
        choices=sorted(PROMPT_BUILDERS),
    )
    parser.add_argument("--per-task", type=int)
    parser.add_argument("--out", type=Path, default=ROOT / "runs/comparison.jsonl")
    args = parser.parse_args()
    cases = corpus()
    selected = []
    for task in dict.fromkeys(args.tasks):
        selected += [c for c in cases if c.task == task][: args.per_task]
    if not selected or (args.per_task is not None and args.per_task < 1):
        parser.error("Нужен хотя бы один кейс")
    print("Кейсы", dict(Counter(c.task for c in selected)), "Всего", len(selected))
    if not args.model:
        return
    models = [client(name) for name in args.model]
    if args.out.suffix != ".jsonl":
        parser.error("--out должен оканчиваться на .jsonl")
    try:
        rates = json.loads(os.getenv("RATES_USD", "{}"))
        if not isinstance(rates, dict) or any(
            not isinstance(v, list)
            or len(v) not in (2, 3)
            or not all(isinstance(x, (int, float)) and x >= 0 for x in v)
            for v in rates.values()
        ):
            raise ValueError()
    except ValueError:
        parser.error("Неверные тарифы RATES_USD в .env")
    if any(c.task == "T3" for c in selected):
        ok, reason = docker_available()
        if not ok:
            raise SystemExit(
                "T3 требует Docker. "
                + reason
                + ". Для частичного запуска укажите --tasks T1 T2 T4 T5"
            )
    collect(selected, models, args.out)
    from scripts.report import report

    report([args.out], args.out.with_suffix(".md"))


if __name__ == "__main__":
    main()
