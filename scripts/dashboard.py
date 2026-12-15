"""A self-contained report. No API credentials, network calls or external assets."""

import base64
import json
import re
from pathlib import Path

ASSETS = Path(__file__).resolve().parents[1] / "assets"


def render(groups, dest, archived, cases=None, *, values=None, pairs=None):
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
            details = {}
            if c.task == "T4":
                reported = set(r["parsed"].get("files", []))
                project = set(re.findall(r"^# (\w+\.py)$", c.metadata["snippet"], re.M))
                details = {
                    "partial": bool(r["parsed"].get("partial_graph")),
                    "allFiles": bool(project) and reported == project,
                    "extra": sorted(reported.difference(c.expected["files"])),
                }
            elif c.task == "T5":
                details = {k: r["parsed"].get(k) for k in ("time", "space")}
            answers[name] = dict(
                **details,
                ok=r["passed"] if c.task == "T3" else None,
                cwe=r["parsed"].get("cwe") if c.task == "T2" else None,
                found=sorted(
                    set(c.expected["files"]).intersection(r["parsed"].get("files", []))
                )
                if c.task == "T4"
                else None,
                named=len(set(r["parsed"].get("files", [])))
                if c.task == "T4"
                else None,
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
    from scripts.metrics import METRICS, summary, intervals
    from scripts.followup import MODELS

    models = {name for name, _ in MODELS.values()} | {
        f"Qwen2.5-Coder-{size}B-Instruct-Q4_K_M" for size in ["0.5", "1.5"]
    }
    full = (
        not archived
        and len(cases) == 500
        and all(set(i["answers"]) == models for i in items)
    )
    rates = {}
    for pool in groups.values():
        for model, rows in pool.items():
            for row in rows.values():
                if row.get("billing"):
                    rates[model] = " / ".join(
                        f"${r:.2f}" for r in row["billing"]["rates"][:2]
                    )
                    break
    stats = dict(
        full=full,
        rates=rates,
        metrics=METRICS,
        values=values if values is not None else summary(groups),
        pairs=pairs if pairs is not None else intervals(groups),
    )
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
