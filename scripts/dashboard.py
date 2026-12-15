"""A self-contained report. No API credentials, network calls or external assets."""

import base64
import json
import re
from pathlib import Path

ASSETS = Path(__file__).resolve().parents[1] / "assets"


def render(groups, dest, archived, cases=None):
    if cases is None:
        from scripts.benchmark import corpus

        cases = {c.case_id: c for c in corpus()}
    items = []
    for cid, c in cases.items():
        answers = {}
        for name, rows in groups.get(c.task, {}).items():
            if cid not in rows:
                continue
            r = rows[cid]
            answers[name] = dict(
                ok=r["passed"],
                ms=r["latency_ms"],
                text=r["raw_output"],
                metrics=r["metrics"],
                cost=(r.get("billing") or {}).get("usd"),
            )
        items.append(
            dict(
                id=cid,
                t=c.task,
                l=c.language,
                question=c.prompt,
                code=c.metadata["snippet"],
                expected=c.expected,
                answers=answers,
            )
        )
    data = json.dumps(
        dict(items=items, archived=archived),
        ensure_ascii=False,
        separators=(",", ":"),
        allow_nan=False,
    )
    template = (ASSETS / "dashboard.html").read_text(encoding="utf-8")
    fields = {
        "FONT": base64.b64encode((ASSETS / "GolosText.ttf").read_bytes()).decode(),
        "OFLLICENSE": (ASSETS / "OFL.txt")
        .read_text(encoding="utf-8")
        .replace("--", "—"),
        "DATA": data.replace("<", r"\u003c")
        .replace(">", r"\u003e")
        .replace("&", r"\u0026"),
    }
    output = re.sub(r"__([A-Z]+)__", lambda m: fields[m[1]], template)
    dest.parent.mkdir(parents=True, exist_ok=True)
    dest.write_text(output, encoding="utf-8")
