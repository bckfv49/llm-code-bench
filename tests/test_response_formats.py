"""Regression cases for reading answers without depending on the model name."""

import json
from pathlib import Path
import pytest
from scripts.benchmark import corpus
from src.schema import Prediction
from src.tasks import task4_impact, task5_explain


@pytest.fixture(scope="module")
def bank():
    return {c.case_id: c for c in corpus()}


def evaluate(case, raw):
    prediction = Prediction(
        case_id=case.case_id, model_name="arbitrary", raw_output=raw
    )
    scorer = task4_impact.score if case.task == "T4" else task5_explain.score
    result = scorer(case, prediction)
    return prediction.parsed, result.metrics


def test_separate_file_list_from_truncated_edges(bank):
    c = bank["T4-001"]
    first = c.expected["files"][0]
    raw = (
        '```json\n{"files": '
        + json.dumps([first, first, "extra.py"])
        + ', "edges":[["a.py","b'
    )
    fields, metrics = evaluate(c, raw)
    assert metrics == {"file_recall": 0.5}
    assert fields["partial_graph"] and fields["edges"] == []


def test_json_after_explanation_and_different_code_block(bank):
    c = bank["T4-001"]
    raw = (
        "```python\n# example\n```\nAnswer\n```JSON\n"
        + json.dumps(c.expected)
        + "\n```"
    )
    fields, metrics = evaluate(c, raw)
    assert fields["edges"] == c.expected["edges"]
    assert fields["files"] == c.expected["files"]
    assert metrics == {"file_recall": 1.0}


@pytest.mark.parametrize(
    "raw",
    [
        '{"files":["shipping.py","tax.',
        '{"outer":{"files":["shipping.py"],"edges":[',
        '{"files":["shipping.py",1],"edges":[]}',
        '{"files":["shipping.py"],"edges":[],"files":["tax.py"',
        '```json\n{"files":["shipping.py"]}\n```\n```json\n{"files":["tax.py"]}\n```',
    ],
)
def test_do_not_guess_cut_off_or_ambiguous_lists(bank, raw):
    fields, metrics = evaluate(bank["T4-001"], raw)
    assert fields["files"] == [] and metrics["file_recall"] == 0


@pytest.mark.parametrize(
    "raw",
    [
        "SUMMARY: An example.\nTIME: O(n)\nSPACE: O(1)",
        "SUMMARY: An example. TIME: O(n), worst case. SPACE: O(1) auxiliary.",
        "**SUMMARY:**\nAn example.\n\n**TIME:**\n- Complexity is O(n).\n- Space is O(1).\n**SPACE:**\nO(1).",
        "**Summary**: An example.\n**Time: O(n)**\n**Space: O(1)**",
    ],
)
def test_equivalent_headings_and_inline_fields(bank, raw):
    fields, metrics = evaluate(bank["T5-001"], raw)
    assert fields == {"summary": "An example.", "time": "O(n)", "space": "O(1)"}
    assert metrics["time_accuracy"] == metrics["space_accuracy"] == 1
    assert metrics["rouge_l"] == task5_explain.rouge_l(
        "An example.", bank["T5-001"].expected["summary"]
    )


def test_no_guesses_from_other_fields(bank):
    fields, metrics = evaluate(
        bank["T5-001"], "SUMMARY: Memory is O(1).\nTIME: O(n) or O(n^2)"
    )
    assert fields == {"summary": "Memory is O(1)."}
    assert metrics["time_accuracy"] == metrics["space_accuracy"] == 0
    assert task5_explain.parse_explanation("TIME: O(min(n,m))")["time"] == "O(min(n,m))"


def test_release_parses_all_complete_lists_and_descriptions(bank):
    # For this release each response contains an explicit list or description.
    lists = descriptions = 0
    for p in Path("results/final").glob("*.jsonl"):
        for r in map(json.loads, p.read_text(encoding="utf-8").splitlines()):
            if r["task"] not in {"T4", "T5"}:
                continue
            fields, metrics = evaluate(bank[r["case_id"]], r["raw_output"])
            assert fields == r["parsed"] and metrics == r["metrics"]
            if r["task"] == "T4":
                assert fields["files"]
                if fields.get("partial_graph"):
                    assert r["finish_reason"] == "length"
                lists += 1
            else:
                assert fields["summary"]
                descriptions += 1
    assert (lists, descriptions) == (480, 150)
