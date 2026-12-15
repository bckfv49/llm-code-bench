"""One provider per job. Credentials stay in the job environment."""

from pathlib import Path
import json
import os
import sys
import time
import re
from scripts.benchmark import corpus, client, collect, fingerprint
from scripts.start import Budget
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
                or type(r.get("passed")) is not bool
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


def main():
    key = sys.argv[1]
    model, secret = PROVIDERS[key]
    cases = corpus()
    path = Path("runs") / (key + ".jsonl")
    done = verify(path, model, cases, False)
    print(f"{model} · {len(done)} / {len(cases)}")
    if len(done) == len(cases):
        return
    path.parent.mkdir(exist_ok=True, parents=True)
    path.touch(exist_ok=True)
    if not os.getenv(secret):
        raise SystemExit("Нет секрета " + secret)
    if key == "gpt" and done and not path.with_suffix(".sqlite").exists():
        raise SystemExit("Нужен исходный журнал расходов GPT.")
    preflight()
    os.environ[secret] = os.environ[secret].strip()
    client_model = client(model)
    budget = Budget(path.with_suffix(".sqlite"))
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
    main()
