"""Interactive Windows launch with a persistent, conservative GPT spending allowance."""

import json
import os
import sqlite3
from contextlib import closing
from getpass import getpass

from scripts.benchmark import ROOT, PROMPT_BUILDERS, SYSTEM, corpus, collect, client
from scripts.report import report
from src.sandbox import docker_available

MODEL = "gpt-5.4-mini"
LIMITS = {"T1": 256, "T2": 400, "T3": 1100, "T4": 800, "T5": 320}
# Integer nanodollars. Standard input costs 750 and output 4500 per token.
CAP = 2_000_000_000
RUNS = ROOT / "runs"
OUT = RUNS / "budget.jsonl"


GPT_PRICES = {
    "openai:gpt-5.4-mini": (750, 4500, 75),
    "openai:gpt-5.4-nano": (200, 1250, 20),
    "openai:gpt-6-luna": (100, 500, 10),
}


def answer_limit(case, name):
    return LIMITS[case.task]


def reserve_for(case, name="openai:gpt-5.4-mini"):
    text = SYSTEM + PROMPT_BUILDERS[case.task](case)
    # Byte count instead of typical tokenizer compression, plus chat framing.
    incoming, outgoing, _ = GPT_PRICES[name]
    if name == "openai:gpt-6-luna":
        incoming = 125  # allow for 1.25x cache writes
    return (len(text.encode("utf-8")) + 256) * incoming + answer_limit(
        case, name
    ) * outgoing


class Budget:
    def __init__(self, path, cap=None):
        self.cap = CAP if cap is None else min(cap, CAP)
        self.path = path
        path.parent.mkdir(parents=True, exist_ok=True)
        with closing(sqlite3.connect(path)) as con, con:
            con.execute(
                "CREATE TABLE IF NOT EXISTS requests(case_id TEXT, reserved INTEGER NOT NULL, blocked INTEGER DEFAULT 0)"
            )

    def prepare(self, model, case):
        model.answer_limit = answer_limit(case, model.name)
        if model.name.startswith("gigachat:"):
            return
        if model.name not in GPT_PRICES:
            raise SystemExit("Для этой модели нет расчёта расходов.")
        self.reserve = reserve_for(case, model.name)
        with closing(sqlite3.connect(self.path)) as con, con:
            con.execute("BEGIN IMMEDIATE")
            used, blocked = con.execute(
                "SELECT COALESCE(SUM(reserved),0), MAX(blocked) FROM requests"
            ).fetchone()
            if blocked or used + self.reserve > self.cap:
                raise SystemExit(
                    "Остановка по лимиту OpenAI. Проверьте расходы в личном кабинете."
                )
            # Keep the whole reservation even on an interrupted or failed request.
            con.execute(
                "INSERT INTO requests(case_id,reserved) VALUES(?,?)",
                (case.case_id, self.reserve),
            )

    def check(self, row):
        if row["model"].startswith("gigachat:"):
            return
        if not row.get("billing") or row["billing"]["usd"] * 1e9 > self.reserve + 0.01:
            with closing(sqlite3.connect(self.path)) as con, con:
                con.execute("UPDATE requests SET blocked=1")
            raise SystemExit(
                "Проверьте счёт OpenAI. Фактический расход не подтверждён или превысил резерв."
            )


def key(var, label):
    if not os.getenv(var):
        value = getpass(
            f"Вставьте {label} и нажмите Enter. Ввод не отображается. "
        ).strip()
        if not value:
            raise SystemExit("Пустой ключ. Запуск отменён.")
        os.environ[var] = value


def main():
    cases = corpus()
    print("LLM Code Bench    |    GPT-5.4 mini и GigaChat")
    print(
        f"Расчёт с запасом на 500 запросов GPT — $"
        + format(sum(map(reserve_for, cases)) / 1e9, ".3f")
    )
    print(
        "Программный лимит GPT — $2 в этой папке. GigaChat использует отдельную квоту или тариф."
    )
    print("1   Проверить обе модели на одном задании (2 запроса)")
    print("2   Сравнить обе модели на 500 заданиях (нужен Docker)")
    print("3   Проверить только GigaChat на одном задании")
    print("4   Сравнить обе модели на 469 заданиях без Docker")
    print("5   Прогнать только GigaChat на 500 заданиях (нужен Docker)")
    print("6   Проверить соединение без ключей и расходов")
    print("0   Выход без запросов")
    mode = input("Выберите номер и нажмите Enter > ").strip()
    if mode == "6":
        from src.giga_tls import check_connections

        check_connections()
        return
    if mode not in ("1", "2", "3", "4", "5"):
        return
    if mode in ("1", "3"):
        cases = cases[:1]
    elif mode == "4":
        cases = [c for c in cases if c.task != "T3"]
    else:
        ready, reason = docker_available()
        if not ready:
            raise SystemExit(reason)
    rates = json.loads(os.getenv("RATES_USD", "{}"))
    if not isinstance(rates, dict):
        raise SystemExit("Проверьте RATES_USD в .env")
    rates["openai:" + MODEL] = [0.75, 4.5, 0.075]
    os.environ["RATES_USD"] = json.dumps(rates)
    key("GIGACHAT_CREDENTIALS", "ключ авторизации GigaChat")
    models = [client("gigachat")]
    if mode not in ("3", "5"):
        key("OPENAI_API_KEY", "ключ OpenAI API")
        models.append(client("openai:" + MODEL))
    ledger = RUNS / "budget.sqlite"
    if OUT.exists() and not ledger.exists():
        raise SystemExit(
            "Не найден журнал бюджета. Верните runs/budget.sqlite из той же папки."
        )
    budget = Budget(ledger)
    try:
        collect(cases, models, OUT, budget=budget)
    finally:
        if OUT.exists() and OUT.stat().st_size:
            report([OUT], OUT.with_suffix(".md"))
            rows = [
                json.loads(line)
                for line in OUT.read_text(encoding="utf-8").splitlines()
            ]
            gpt = [r for r in rows if r["model"] == "openai:" + MODEL]
            if gpt and all(r.get("billing") for r in gpt):
                print(
                    "Расчёт по сохранённым ответам GPT — $"
                    + format(sum(r["billing"]["usd"] for r in gpt), ".6f")
                )
            print("Отчёт по всем накопленным ответам — runs/budget.html")
    print("Готово. Для продолжения запустите START.bat в этой же папке.")


if __name__ == "__main__":
    main()
