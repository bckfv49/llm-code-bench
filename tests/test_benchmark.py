from collections import Counter
import json
from types import SimpleNamespace
import httpx
import pytest
from scripts.benchmark import corpus, collect, price
from scripts.report import paired, report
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
            assert score(c, json.dumps(c.expected)).passed
            assert not score(c, '{"files":[],"edges":[]}').passed
            assert not score(c, "bad").passed
        if c.task == "T5":
            raw = "\n".join(f"{k.upper()}: {v}" for k, v in c.expected.items())
            assert score(c, raw).passed
            assert not score(c, raw.split("\n")[0]).passed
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
            ).passed


def test_missing_fix(all_cases):
    assert not score(all_cases[1], "TYPE: unused-import").passed
    assert score(all_cases[1], "TYPE: unused-import\nFIX: DELETE").passed
    assert not score(all_cases[8], "TYPE: ZeroDivisionError\nFIX: DELETE").passed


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
    assert row["passed"] and row["billing"]["usd"] == pytest.approx(0.0001065)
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
    assert paired(a, b) == (1, 1, 1, 1)
    assert paired(a, {}) is None
