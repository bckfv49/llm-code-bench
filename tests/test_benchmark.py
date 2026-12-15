from collections import Counter
import json
from types import SimpleNamespace
import httpx
import pytest
from scripts.benchmark import corpus, collect, price
from scripts.report import report
from scripts.metrics import intervals
from scripts.build_corpus import valid
from src.evaluator import SCORERS, PROMPT_BUILDERS
from src.harness import GigaChatClient, OpenAIClient, SYSTEM
from src.schema import Prediction
from src.similarity import similarity


@pytest.fixture(scope="module")
def all_cases():
    return corpus()


def score(case, raw):
    return SCORERS[case.task](
        case, Prediction(case_id=case.case_id, model_name="test", raw_output=raw)
    )


def test_cases(all_cases):
    assert Counter(c.task for c in all_cases) == dict(
        T1=341, T2=23, T3=31, T4=80, T5=25
    )
    for c in all_cases:
        assert "ORACLE_" not in PROMPT_BUILDERS[c.task](c)
        if c.task == "T4":
            assert score(c, json.dumps(c.expected)).metrics == {"file_recall": 1.0}
            assert score(c, '{"files":[],"edges":[]}').metrics["file_recall"] == 0
            assert score(c, "bad").metrics["file_recall"] == 0
        if c.task == "T5":
            raw = "\n".join(f"{k.upper()}: {v}" for k, v in c.expected.items())
            assert score(c, raw).metrics["rouge_l"] == 1
            assert score(c, raw.split("\n")[0]).metrics["time_accuracy"] == 0
        if c.task == "T1" and c.metadata.get("changed_line"):
            bad = c.metadata["snippet"]
            assert not valid(bad, c.language)
            lines = bad.splitlines()
            i = c.metadata["changed_line"] - 1
            lines[i] = (
                lines[i][: len(lines[i]) - len(lines[i].lstrip())] + c.expected["fix"]
            )
            assert valid("\n".join(lines), c.language)
            assert score(
                c, "TYPE: {error_type}\nFIX: {fix}".format(**c.expected)
            ).metrics == {"exact_match": 1, "type_accuracy": 1}


def test_missing_fix(all_cases):
    assert score(all_cases[1], "TYPE: unused-import").metrics["exact_match"] == 0
    assert (
        score(all_cases[1], "TYPE: unused-import\nFIX: DELETE").metrics["exact_match"]
        == 1
    )
    assert (
        score(all_cases[8], "TYPE: ZeroDivisionError\nFIX: DELETE").metrics[
            "exact_match"
        ]
        == 0
    )


def test_api_and_resume(all_cases, monkeypatch, tmp_path):
    monkeypatch.setenv("OPENAI_API_KEY", "fake")
    monkeypatch.delenv("LOCAL_LLM_API_KEY", raising=False)
    monkeypatch.delenv("RATES_USD", raising=False)
    model = OpenAIClient("gpt-5.4-mini")
    assert (
        "authorization"
        not in OpenAIClient("local", base_url="http://localhost:8000/v1")._http.headers
    )
    calls = []

    def mock(url, json):
        calls.append(json)
        return httpx.Response(
            200,
            request=httpx.Request("POST", url),
            json={
                "choices": [
                    {"message": {"content": "TYPE: SyntaxError\nFIX: if x == 1:"}}
                ],
                "usage": {
                    "prompt_tokens": 100,
                    "completion_tokens": 10,
                    "prompt_tokens_details": {"cached_tokens": 20},
                },
            },
        )

    monkeypatch.setattr(model._http, "post", mock)
    path = tmp_path / "test.jsonl"
    for _ in range(2):
        collect(all_cases[:1], [model], path)
    assert len(calls) == 1 and calls[0]["messages"][0]["content"] == SYSTEM
    assert calls[0]["reasoning_effort"] == "none"
    row = json.loads(path.read_text())
    assert (
        row["passed"] is None
        and row["metrics"]["exact_match"] == 1
        and row["billing"]["usd"] == pytest.approx(0.0001065)
    )
    assert price("unknown", {}) is None
    report([path], path.with_suffix(".md"))
    assert "1/1" in path.with_suffix(".md").read_text(encoding="utf-8")
    changed = all_cases[0].model_copy(deep=True)
    changed.metadata["snippet"] = "changed"
    with pytest.raises(ValueError):
        collect([changed], [model], path)


def test_gigachat(monkeypatch):
    monkeypatch.setenv("GIGACHAT_CREDENTIALS", "fake")
    client = GigaChatClient()

    def mock(body):
        assert body.messages[0].content == SYSTEM and body.messages[1].content == "user"
        return SimpleNamespace(
            choices=[SimpleNamespace(message=SimpleNamespace(content="answer"))],
            usage=SimpleNamespace(
                model_dump=lambda: dict(prompt_tokens=5, completion_tokens=2)
            ),
        )

    client._giga = SimpleNamespace(chat=mock)
    pred = client.predict("id", "user")
    assert pred.raw_output == "answer" and pred.tokens_in == 5 and pred.tokens_out == 2


def test_similarity():
    code = "def f(x): return x + 1"
    assert similarity(code, code) == {"ast_ted": 0, "codebleu": 1}
    assert similarity(code, "def f(x): return x - 1")["ast_ted"] > 0
    assert similarity(code, "invalid!!!") == {}


def test_bootstrap():
    a = {"a": {"passed": True}, "b": {"passed": False}}
    b = {"a": {"passed": False}, "c": {"passed": True}}
    groups = {"T3": {"A": a, "B": b}}
    result = intervals(groups)[0]
    assert (result["n"], result["delta"], result["low"], result["high"]) == (1, 1, 1, 1)
    assert intervals({"T3": {"A": a, "B": {}}}) == []


def test_partial_recall_and_graph_are_independent(all_cases):
    c = next(c for c in all_cases if c.task == "T4")
    files = c.expected["files"]
    assert len(files) == 2
    for edges in ([], c.expected["edges"], None):
        result = score(
            c, json.dumps({"files": [files[0], files[0], "extra.py"], "edges": edges})
        )
        assert result.passed is None
        assert result.metrics == {"file_recall": 0.5}
    assert score(
        c, json.dumps({"files": files + ["extra.py"], "edges": []})
    ).metrics == {"file_recall": 1}


def test_fractional_bootstrap():
    def row(x):
        return {"metrics": {"file_recall": x}}

    d = intervals({"T4": {"A": {"id": row(0.75)}, "B": {"id": row(0.25)}}})[0]
    assert d["low"] == d["high"] == d["delta"] == 0.5


def test_no_arbitrary_thresholds(all_cases):
    for c in all_cases:
        if c.task != "T3":
            assert score(c, "text").passed is None
