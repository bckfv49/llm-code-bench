import json
from zipfile import ZipFile
from scripts.benchmark import corpus, fingerprint
from scripts.share import build
from scripts.dashboard import render


def test_standalone_html_escapes_text(tmp_path):
    c = corpus()[0].model_copy(deep=True)
    c.metadata["snippet"] = "</script><script>unexpected()</script>"
    out = tmp_path / "view.html"
    render({}, out, True, {c.case_id: c})
    html = out.read_text(encoding="utf-8")
    assert html.count("</script>") == 2
    assert "data:font/ttf;base64," in html
    assert "__DATA__" not in html


def test_share_contains_only_selected_records(tmp_path):
    root = tmp_path
    (root / "runs").mkdir()
    (root / ".env").write_text("PRIVATE_TEST_DATA")
    (root / "runs/budget.sqlite").write_text("PRIVATE_TEST_DATA")
    (root / "DASHBOARD.html").write_text("old")
    (root / "PACKAGE.txt").write_text("DASHBOARD.html\nPACKAGE.txt\n")
    c = corpus()[0]
    record = dict(
        case_id=c.case_id,
        task=c.task,
        model="test-model",
        raw_output="TYPE: SyntaxError\nFIX: if x == 1:",
        latency_ms=110,
        fingerprint=fingerprint(c),
    )
    (root / "runs/budget.jsonl").write_text(json.dumps(record) + "\n")
    build(root)
    with ZipFile(root / "CodeBench-Share.zip") as z:
        assert set(z.namelist()) == {
            "LLM-Code-Bench/" + f
            for f in (
                "DASHBOARD.html",
                "PACKAGE.txt",
                "results/submission.jsonl",
                "results/submission.md",
            )
        }
        assert b"test-model" in z.read("LLM-Code-Bench/DASHBOARD.html")
        assert all(b"PRIVATE_TEST_DATA" not in z.read(f) for f in z.namelist())
