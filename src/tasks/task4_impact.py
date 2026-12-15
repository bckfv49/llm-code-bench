import ast
import json
from ..schema import CaseResult


def graph(files):
    edges = set()
    for path, code in files.items():
        tree = ast.parse(code)
        imports = {
            a.asname or a.name: node.module + ".py"
            for node in tree.body
            if isinstance(node, ast.ImportFrom)
            for a in node.names
        }
        for node in ast.walk(tree):
            if (
                isinstance(node, ast.Call)
                and isinstance(node.func, ast.Name)
                and node.func.id in imports
            ):
                edges.add((path, imports[node.func.id]))
    return sorted(edges)


def build_prompt(case, include_oracle=False):
    return (
        "List every cross-file call edge [caller_file, callee_file] and files requiring edits. "
        "Use filenames including .py. Include the definition and direct callers only; callers "
        "supply a constant locally, so their signatures stay unchanged. Return JSON only "
        '{"files":["..."],"edges":[["...","..."]]}. '
        + case.prompt
        + "\n"
        + case.metadata["snippet"]
    )


def score(case, pred):
    try:
        answer = json.loads(
            pred.raw_output.strip()
            .removeprefix(chr(96) * 3 + "json")
            .removesuffix(chr(96) * 3)
        )
        files = answer.get("files", []) if isinstance(answer, dict) else []
        edges = answer.get("edges", []) if isinstance(answer, dict) else []
    except (ValueError, TypeError):
        files, edges = [], []
    if not isinstance(files, list) or not all(isinstance(s, str) for s in files):
        files = []
    if not isinstance(edges, list) or not all(
        isinstance(e, list) and len(e) == 2 and all(isinstance(s, str) for s in e)
        for e in edges
    ):
        edges = []
    # Keep the requested graph for inspection. Its completeness is not a gate.
    pred.parsed = {"files": files, "edges": edges}
    affected = set(case.expected["files"])
    recall = len(affected.intersection(files)) / len(affected)
    return CaseResult(
        case_id=case.case_id,
        model_name=pred.model_name,
        task="T4",
        metrics={"file_recall": recall},
        passed=None,
    )
