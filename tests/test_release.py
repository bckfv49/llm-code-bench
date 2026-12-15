import json
from pathlib import Path
import csv
import sqlite3
from contextlib import closing
import pytest
import httpx
from scripts.benchmark import corpus, fingerprint
from scripts.start import reserve_for, CAP
from scripts.followup import MODELS, ALLOWANCE, MARGIN, reserved
from scripts.cloud import verify, run_cases


def test_screen_retains_500():
    cs = corpus()
    diff = json.loads(Path("data/candidates/replacement.json").read_text())
    ids = {c.case_id for c in cs}
    assert set(diff["add"]) <= ids and not set(diff["remove"]) & ids
    audits = []
    for f in ("external.csv", "external-java.csv", "external-cpp.csv"):
        with (Path("results") / f).open(encoding="utf-8") as file:
            audits.extend(csv.DictReader(file))
    assert len(audits) == len(cs) == 500
    assert {r["id"] for r in audits} == ids
    assert all(float(r["cosine"]) < 0.95 for r in audits)
    for k, allowance in ALLOWANCE.items():
        subset = cs if k != "gpt" else [c for c in cs if c.case_id in diff["add"]]
        assert sum(reserve_for(c, MODELS[k][0]) for c in subset) < allowance
    assert sum(map(reserve_for, cs)) + sum(ALLOWANCE.values()) + MARGIN < CAP


def test_verify_rejects_bad_rows(tmp_path):
    c = corpus()[0]
    row = dict(
        model="test",
        raw_output="x",
        task=c.task,
        case_id=c.case_id,
        passed=None,
        metrics={"exact_match": 0, "type_accuracy": 0},
        fingerprint=fingerprint(c),
    )
    p = tmp_path / "responses.jsonl"
    p.write_text(json.dumps(row) + "\n")
    assert verify(p, "test", [c]) == {c.case_id}
    for bad in (
        dict(raw_output=" "),
        dict(passed=True),
        dict(metrics={}),
        dict(pending=True),
        dict(error="api"),
        dict(baseline=True),
        dict(fingerprint="x"),
    ):
        p.write_text(json.dumps({**row, **bad}) + "\n")
        with pytest.raises(ValueError):
            verify(p, "test", [c])
    p.write_text((json.dumps(row) + "\n") * 2)
    with pytest.raises(ValueError):
        verify(p, "test", [c])


@pytest.mark.parametrize("key", ["nano54", "luna"])
def test_secondary_run(monkeypatch, tmp_path, key):
    from scripts import cloud

    monkeypatch.setattr(cloud, "preflight", lambda: None)
    monkeypatch.setenv("OPENAI_API_KEY", "mock")
    monkeypatch.setenv("RATES_USD", "{}")
    replies = []

    def mock(self, url, json):
        replies.append(json)
        assert json["max_completion_tokens"] == 256
        assert json["reasoning_effort"] == "none"
        return httpx.Response(
            200,
            request=httpx.Request("POST", url),
            json={
                "choices": [
                    {"message": {"content": "TYPE: SyntaxError\nFIX: if x == 1:"}}
                ],
                "usage": {"prompt_tokens": 220, "completion_tokens": 9},
            },
        )

    monkeypatch.setattr(httpx.Client, "post", mock)
    model, secret = MODELS[key]
    p = tmp_path / "test.jsonl"
    db = tmp_path / "ledger.sqlite"
    for _ in range(2):
        run_cases(key, model, secret, corpus()[:1], p, ALLOWANCE[key], db)
    assert len(replies) == 1
    assert json.loads(p.read_text())["billing"]["usd"] > 0
    with pytest.raises(ValueError):
        reserved(db)
    with closing(sqlite3.connect(db)) as con, con:
        con.executemany(
            "INSERT INTO requests(case_id,reserved) VALUES(?,?)",
            [(str(i), 1) for i in range(499)],
        )
    assert reserved(db) > 0
