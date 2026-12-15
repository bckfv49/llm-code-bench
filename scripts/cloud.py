"""One provider per job. Credentials stay in the job environment."""

from pathlib import Path
import json
import os
import sys
import time
import re
from scripts.benchmark import corpus, client, collect, fingerprint
from scripts.start import Budget, GPT_PRICES
from src.sandbox import docker_available, DockerSandbox

PROVIDERS = {
    "gpt": ("openai:gpt-5.4-mini", "OPENAI_API_KEY"),
    "giga": ("gigachat:GigaChat-2-Pro", "GIGACHAT_CREDENTIALS"),
}


def verify(path, model, cases, require_all=True):
    expected = {c.case_id: c for c in cases}
    seen = set()
    if path.exists():
        for line in path.read_text(encoding="utf-8").splitlines():
            r = json.loads(line)
            k = r["case_id"]
            if (
                k not in expected
                or k in seen
                or r["model"] != model
                or r.get("error")
                or r.get("baseline")
                or r["task"] != expected[k].task
                or r.get("fingerprint") != fingerprint(expected[k])
                or not (r.get("raw_output") or "").strip()
                or r.get("pending")
                or (r["task"] == "T3" and type(r.get("passed")) is not bool)
                or ("passed" not in r)
                or (r["task"] != "T3" and (r["passed"] is not None or not r.get("metrics")))
            ):
                raise ValueError(f"Недостоверная строка {k}")
            seen.add(k)
    if require_all and seen != set(expected):
        raise ValueError(f"Получено {len(seen)} из {len(expected)}")
    return seen


def preflight():
    ready, reason = docker_available()
    if not ready:
        raise SystemExit(reason)
    r = DockerSandbox().run("print(7 * 9)")
    if not r.ok or r.stdout.strip() != "63":
        raise SystemExit("Контрольный запуск Docker не прошёл.")


def run_cases(key, model, secret, cases, path, cap=None, ledger=None):
    if model in GPT_PRICES:
        rates = json.loads(os.getenv("RATES_USD", "{}"))
        rates[model] = [v / 1000 for v in GPT_PRICES[model]]
        os.environ["RATES_USD"] = json.dumps(rates)
    done = verify(path, model, cases, False)
    print(f"{model} · {len(done)} / {len(cases)}")
    if len(done) == len(cases):
        return
    path.parent.mkdir(exist_ok=True, parents=True)
    path.touch(exist_ok=True)
    if not os.getenv(secret):
        raise SystemExit("Нет секрета " + secret)
    if (
        model in GPT_PRICES
        and done
        and not (ledger or path.with_suffix(".sqlite")).exists()
    ):
        raise SystemExit("Нужен исходный журнал расходов GPT.")
    preflight()
    os.environ[secret] = os.environ[secret].strip()
    client_model = client(model)
    budget = Budget(ledger or path.with_suffix(".sqlite"), cap)
    for i, c in enumerate(cases, 1):
        if c.case_id in done:
            continue
        for attempt in range(3):
            try:
                collect([c], [client_model], path, budget=budget)
                break
            except SystemExit as exc:
                transient = any(
                    s in str(exc)
                    for s in (
                        "429",
                        "502",
                        "503",
                        "504",
                        "ReadTimeout",
                        "ConnectTimeout",
                        "пустой ответ",
                    )
                )
                if not transient or attempt == 2:
                    status = re.search(r"\b[45]\d{2}\b", str(exc))
                    reason = (
                        "HTTP " + status[0]
                        if status
                        else next(
                            (
                                s
                                for s in (
                                    "ConnectError",
                                    "ReadTimeout",
                                    "ConnectTimeout",
                                    "сертификат",
                                    "лимиту",
                                    "пустой ответ",
                                    "расход",
                                )
                                if s in str(exc)
                            ),
                            "ошибка API",
                        )
                    )
                    raise SystemExit(
                        f"{model} · {c.case_id} · {reason}. Сохранены предыдущие ответы."
                    ) from None
                time.sleep(10 * 2**attempt)
        if i % 20 == 0:
            print(f"{i}/{len(cases)}", flush=True)
    verify(path, model, cases)


if __name__ == "__main__":
    key = sys.argv[1]
    run_cases(key, *PROVIDERS[key], corpus(), Path("runs") / (key + ".jsonl"))
