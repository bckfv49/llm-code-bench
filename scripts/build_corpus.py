"""Rebuild the syntax corpus from five pinned, clean source trees."""

import ast
import hashlib
import json
import random
import re
import shutil
import subprocess
import sys
import textwrap
from pathlib import Path

from tree_sitter import Language, Parser
import tree_sitter_java
import tree_sitter_cpp

DATA = Path(__file__).resolve().parents[1] / "data"
SOURCES = [
    (
        "pallets/flask",
        "49943b5a94413a530761350f04e896f76e8d620e",
        "src/flask",
        "python",
        "web",
        "LICENSE.txt",
    ),
    (
        "scikit-learn/scikit-learn",
        "71b0fffcd446acc247eb3765ebf5581e79aec801",
        "sklearn",
        "python",
        "ml",
        "COPYING",
    ),
    (
        "giampaolo/psutil",
        "6cd3813ef66d6f71b7cad24f8d2a731b5a2ee50c",
        "psutil",
        "python",
        "system",
        "LICENSE",
    ),
    (
        "zxing/zxing",
        "1ef99b74a35fd8bd9ab509359fd1083f221e1a63",
        "core/src/main/java",
        "java",
        "imaging",
        "LICENSE",
    ),
    (
        "TheAlgorithms/C-Plus-Plus",
        "51625c11398caaa4ebcecf14e1f4e49dc1c9088e",
        ".",
        "cpp",
        "algorithms",
        "LICENSE",
    ),
]


def functions(path, lang):
    raw = path.read_bytes()
    if lang == "python":
        lines = raw.decode().splitlines()
        for f in ast.walk(ast.parse(raw)):
            if isinstance(f, ast.FunctionDef) and 5 <= f.end_lineno - f.lineno < 35:
                yield (
                    f.lineno,
                    textwrap.dedent("\n".join(lines[f.lineno - 1 : f.end_lineno])),
                )
    else:
        parser = parsers[lang]
        stack = [parser.parse(raw).root_node]
        while stack:
            node = stack.pop()
            if (
                node.type in ("method_declaration", "function_definition")
                and not node.has_error
            ):
                if 5 <= node.end_point.row - node.start_point.row < 35:
                    yield node.start_point.row + 1, node.text.decode()
            else:
                stack.extend(node.named_children)


parsers = {
    "java": Parser(Language(tree_sitter_java.language())),
    "cpp": Parser(Language(tree_sitter_cpp.language())),
}


def valid(code, lang):
    if lang == "python":
        try:
            compile(code, "<sample>", "exec")
            return True
        except SyntaxError:
            return False
    if lang == "java":
        code = "class Check {\n" + code + "\n}"
    return not parsers[lang].parse(code.encode()).root_node.has_error


def mutate(code, lang, rng):
    if not valid(code, lang):
        return
    lines = code.splitlines()
    candidates = []
    for i, line in enumerate(lines):
        s = line.strip()
        if not s or len(s) > 115 or s.startswith(("#", "/", "*", "@")):
            continue
        if lang == "python":
            if s.endswith(":") and re.match(
                r"(if|elif|for|while|def|else|try|except|with)\b", s
            ):
                candidates.append((i, line.rstrip()[:-1], "colon"))
            if s.endswith(")") and "(" in s and "#" not in s:
                candidates.append((i, line.rstrip()[:-1], "parenthesis"))
        else:
            if s.endswith(";") and len(s) > 5:
                candidates.append((i, line.rstrip()[:-1], "semicolon"))
            if s.endswith(") {"):
                candidates.append((i, line.rstrip()[:-3] + " {", "parenthesis"))
    rng.shuffle(candidates)
    for i, bad, kind in candidates:
        changed = lines.copy()
        changed[i] = bad
        snippet = "\n".join(changed)
        if not valid(snippet, lang):
            return snippet, i, lines[i].strip(), kind


def build(base, reserve=False):
    rng = random.Random(42)
    rows, seen = [], set()
    shingles = []
    notices = DATA / "licenses"
    notices.mkdir(exist_ok=True)
    for repo, rev, folder, lang, domain, license_file in SOURCES:
        name = repo.split("/")[-1]
        root = base / name

        def git(*args):
            return subprocess.check_output(
                ["git", "-C", str(root), *args], text=True
            ).strip()

        if git("rev-parse", "HEAD") != rev or git("status", "--porcelain"):
            raise ValueError(f"Expected clean checkout of {repo} at {rev}")
        shutil.copyfile(root / license_file, notices / (name + ".txt"))
        if name == "zxing":
            shutil.copyfile(root / "NOTICE", notices / "zxing-NOTICE.txt")
        paths = sorted(
            (root / folder).rglob("*." + ("py" if lang == "python" else lang)),
            key=lambda p: p.as_posix(),
        )
        rng.shuffle(paths)
        limit = 110 if reserve and lang == "java" else 60
        count = 0
        for path in paths:
            if "tests" in path.parts or path.name.startswith("test_"):
                continue
            for lineno, code in functions(path, lang):
                if (
                    len(code) > 1300
                    or "password" in code.lower()
                    or "secret" in code.lower()
                ):
                    continue
                key = re.sub(r"\s+", "", code)
                if key in seen:
                    continue
                grams = {key[i : i + 5] for i in range(len(key) - 4)}
                if any(
                    2 * len(grams & g) >= 0.8 * (len(grams) + len(g)) for g in shingles
                ):
                    continue
                result = mutate(code, lang, rng)
                if not result:
                    continue
                snippet, index, fix, kind = result
                seen.add(key)
                shingles.append(grams)
                path_rel = path.relative_to(root).as_posix()
                suffix = hashlib.sha256(snippet.encode()).hexdigest()[:14]
                rows.append(
                    dict(
                        case_id=f"T1-{lang}-{suffix}",
                        task="T1",
                        language=lang,
                        prompt="",
                        expected={"error_type": "missing-" + kind, "fix": fix},
                        metadata=dict(
                            snippet=snippet,
                            source=f"https://github.com/{repo}/blob/{rev}/{path_rel}#L{lineno}",
                            domain=domain,
                            pattern=kind,
                            changed_line=index + 1,
                            license_file=f"licenses/{name}.txt",
                            modification="Extracted function with one punctuation deletion",
                            difficulty="basic",
                        ),
                    )
                )
                count += 1
                if count == limit:
                    break
            if count == limit:
                break
        print(name, count)
        if count != limit:
            raise ValueError(name)
        if reserve and lang == "java":
            target = Path("runs/java-candidates.jsonl")
            target.parent.mkdir(exist_ok=True)
            target.write_text(
                "".join(
                    json.dumps(r, ensure_ascii=False) + "\n"
                    for r in rows
                    if r["language"] == "java"
                ),
                encoding="utf-8",
            )
            return
    (DATA / "task1_lint" / "sources.jsonl").write_text(
        "".join(json.dumps(r, ensure_ascii=False) + "\n" for r in rows),
        encoding="utf-8",
    )


if __name__ == "__main__":
    build(Path(sys.argv[1]).resolve(), "--reserve" in sys.argv)
