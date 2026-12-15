"""Static similarity for Python refactorings. Never runs the candidate."""

import ast
from codebleu import calc_codebleu
from zss import simple_distance


def label(node):
    attrs = [
        str(val)
        for _, val in ast.iter_fields(node)
        if not isinstance(val, (ast.AST, list))
    ]
    return repr((type(node).__name__, attrs))


def similarity(reference, candidate):
    if not candidate or len(candidate) > 12000:
        return {}
    try:
        trees = [ast.parse(s) for s in (reference, candidate)]
        if any(sum(1 for _ in ast.walk(tree)) > 180 for tree in trees):
            return {}
        distance = simple_distance(
            *trees,
            get_children=lambda n: list(ast.iter_child_nodes(n)),
            get_label=label,
            label_dist=lambda a, b: int(a != b),
        )
        bleu = calc_codebleu([reference], [candidate], lang="python")["codebleu"]
        return {"ast_ted": float(distance), "codebleu": float(bleu)}
    except (ValueError, RecursionError, SyntaxError, IndexError, ZeroDivisionError):
        return {}
