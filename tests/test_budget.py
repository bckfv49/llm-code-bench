import json
import sqlite3
from contextlib import closing
from types import SimpleNamespace
import pytest
import httpx
from scripts import start
from scripts.benchmark import corpus
from src.harness import GigaChatClient


def test_full_estimate_and_cap(tmp_path, monkeypatch):
    cases = corpus()
    assert sum(map(start.reserve_for, cases)) < start.CAP
    model = SimpleNamespace(name="openai:gpt-5.4-mini")
    path = tmp_path / "budget.sqlite"
    monkeypatch.setattr(start, "CAP", start.reserve_for(cases[0]))
    start.Budget(path).prepare(model, cases[0])
    with pytest.raises(SystemExit):
        start.Budget(path).prepare(model, cases[0])


def test_stop_when_usage_absent(tmp_path):
    model = SimpleNamespace(name="openai:gpt-5.4-mini")
    case = corpus()[0]
    budget = start.Budget(tmp_path / "budget.sqlite")
    budget.prepare(model, case)
    with pytest.raises(SystemExit):
        budget.check({"model": model.name, "billing": None})
    with pytest.raises(SystemExit):
        budget.prepare(model, case)


def test_menu(tmp_path, monkeypatch):
    monkeypatch.setattr(start, "RUNS", tmp_path)
    monkeypatch.setattr(start, "OUT", tmp_path / "budget.jsonl")
    monkeypatch.setattr("builtins.input", lambda _: "1")
    monkeypatch.setenv("OPENAI_API_KEY", "fake-openai")
    monkeypatch.setenv("GIGACHAT_CREDENTIALS", "fake-giga")
    monkeypatch.setenv("RATES_USD", "{}")
    calls = []

    def mock(self, url, json):
        calls.append(url)
        assert json["max_completion_tokens"] == 256
        return httpx.Response(
            200,
            request=httpx.Request("POST", url),
            json={
                "choices": [
                    {"message": {"content": "TYPE: SyntaxError\nFIX: if x == 1:"}}
                ],
                "usage": {"prompt_tokens": 200, "completion_tokens": 12},
            },
        )

    monkeypatch.setattr(httpx.Client, "post", mock)

    def giga(self, prompt):
        assert self.answer_limit == 256
        return "TYPE: SyntaxError\nFIX: if x == 1:"

    monkeypatch.setattr(GigaChatClient, "complete", giga)
    start.main()
    start.main()
    assert len(calls) == 1
    assert (tmp_path / "budget.html").exists()
    contents = start.OUT.read_text(encoding="utf-8")
    assert "fake-" not in contents
    assert len([json.loads(r) for r in contents.splitlines()]) == 2
    with closing(sqlite3.connect(tmp_path / "budget.sqlite")) as con:
        assert con.execute("SELECT COUNT(*) FROM requests").fetchone()[0] == 1
