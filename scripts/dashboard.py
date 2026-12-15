"""A self-contained report. No API credentials, network calls or external assets."""

import base64
from itertools import combinations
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
                limited=r.get("finish_reason") == "length"
                or bool(
                    r.get("answer_limit")
                    and (r.get("usage") or {}).get("completion_tokens")
                    == r["answer_limit"]
                ),
                ms=r["latency_ms"],
                text=r["raw_output"],
                metrics=r["metrics"],
                cost=(r.get("billing") or {}).get("usd"),
                input=(r.get("usage") or {}).get("prompt_tokens"),
                output=(r.get("usage") or {}).get("completion_tokens"),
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
    stats = None
    if not archived and len(cases) == 500:
        from scripts.report import paired
        from scripts.followup import MODELS

        models = {name for name, _ in MODELS.values()} | {
            f"Qwen2.5-Coder-{size}B-Instruct-Q4_K_M" for size in ["0.5", "1.5"]
        }
        if all(set(i["answers"]) == models for i in items):
            pools = {
                m: {key: groups[c.task][m][key] for key, c in cases.items()}
                for m in models
            }
            rates = {}
            for m in sorted(models):
                rec = next(iter(pools[m].values()))
                if rec.get("billing"):
                    rates[m] = " / ".join(
                        f"${r:.2f}" for r in rec["billing"]["rates"][:2]
                    )
            pairs = []
            for a, b in combinations(sorted(models), 2):
                _, d, l, h = paired(pools[a], pools[b])
                pairs.append([a, b, 100 * d, 100 * l, 100 * h])
            stats = dict(rates=rates, pairs=pairs)
    data = json.dumps(
        dict(items=items, archived=archived, stats=stats),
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
