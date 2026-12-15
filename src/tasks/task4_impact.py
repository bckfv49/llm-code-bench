import ast
import json
import re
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


_FENCE = re.compile(
    r"^[ \t]*```(?:json)?[ \t]*\r?\n(?=\s*\{)(.*?)(?:^[ \t]*```[ \t]*\r?$|\Z)",
    re.I | re.S | re.M,
)
_FILES_FIRST = re.compile(r'^\{\s*"files"\s*:\s*')
_GRAPH_START = re.compile(r'^\s*,\s*"edges"\s*:\s*\[')


def parse_impact(raw):
    """Read one JSON object. A cut-off graph must not erase a complete file list."""
    text = raw.strip()
    if not text.startswith("{"):
        blocks = [b.strip() for b in _FENCE.findall(text) if b.lstrip().startswith("{")]
        if len(blocks) != 1:
            return {}
        text = blocks[0]
    try:
        obj = json.loads(text)
        if isinstance(obj, dict):
            return {"files": obj.get("files", []), "edges": obj.get("edges", [])}
        return {}
    except (ValueError, RecursionError):
        # Only recover a closed, top-level array immediately before an unfinished
        # edges array. Do not repair guesses, nested objects or cut-off filenames.
        prefix = _FILES_FIRST.match(text)
        if not prefix or text.endswith("}"):
            return {}
        try:
            files, end = json.JSONDecoder().raw_decode(text, prefix.end())
        except (ValueError, RecursionError):
            return {}
        rest = text[end:]
        if not _GRAPH_START.match(rest) or '"files"' in rest:
            return {}
        return {"files": files, "edges": [], "partial_graph": True}


def score(case, pred):
    answer = parse_impact(pred.raw_output)
    files = answer.get("files", [])
    edges = answer.get("edges", [])
    if not isinstance(files, list) or not all(isinstance(s, str) for s in files):
        files = []
    if not isinstance(edges, list) or not all(
        isinstance(e, list) and len(e) == 2 and all(isinstance(s, str) for s in e)
        for e in edges
    ):
        edges = []
    # Keep the requested graph for inspection. Its completeness is not a gate.
    pred.parsed = {"files": files, "edges": edges}
    if answer.get("partial_graph"):
        pred.parsed["partial_graph"] = True
    affected = set(case.expected["files"])
    recall = len(affected.intersection(files)) / len(affected)
    return CaseResult(
        case_id=case.case_id,
        model_name=pred.model_name,
        task="T4",
        metrics={"file_recall": recall},
        passed=None,
    )
