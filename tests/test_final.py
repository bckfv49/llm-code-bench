from contextlib import closing
import csv
import json
from pathlib import Path
import sqlite3

import pytest

from scripts.release import MODEL_IDS, OUT, corpus, database, records
from scripts.audit import review_form


def test_sqlite_and_all_answers(tmp_path):
    cs = corpus()
    paths = [OUT / f"{name}.jsonl" for name in MODEL_IDS]
    dest = tmp_path / "answers.sqlite"
    database(records(paths, cs), cs, dest)
    with closing(sqlite3.connect(dest)) as db:
        assert db.execute("SELECT COUNT(*) FROM cases").fetchone() == (500,)
        assert db.execute("SELECT COUNT(*) FROM answers").fetchone() == (3000,)
        assert db.execute("SELECT COUNT(passed) FROM answers").fetchone() == (186,)
        assert db.execute(
            "SELECT count(*) FROM scores WHERE task='T4' AND json_extract(metrics,'$.file_recall')>0"
        ).fetchone() == (6,)
        assert db.execute("SELECT count(*) FROM scores").fetchone() == (30,)
        assert db.execute(
            "SELECT DISTINCT count(*) FROM answers GROUP BY case_id"
        ).fetchall() == [(6,)]
        assert db.execute(
            "SELECT DISTINCT count(*) FROM answers GROUP BY model"
        ).fetchall() == [(500,)]


def test_first_100_template(tmp_path):
    cs = corpus()[:100]
    template = Path("results/first100.csv")
    with template.open(encoding="utf-8-sig", newline="") as src:
        assert [x["case_id"] for x in csv.DictReader(src)] == [c.case_id for c in cs]
    path = tmp_path / "review.csv"
    path.write_text("reviewed")
    review_form(path, cs)
    assert path.read_text() == "reviewed"


def test_score_tampering(tmp_path):
    row = json.loads((OUT / "gpt.jsonl").read_text(encoding="utf-8").splitlines()[0])
    path = tmp_path / "gpt.jsonl"
    row["metrics"]["exact_match"] = 1 - row["metrics"]["exact_match"]
    path.write_text(json.dumps(row) + "\n")
    with pytest.raises(ValueError, match="Score drift"):
        list(records([path], [c for c in corpus() if c.case_id == row["case_id"]]))
