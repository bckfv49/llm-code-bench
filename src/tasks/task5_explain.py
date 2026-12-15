import re
from ..schema import CaseResult


def build_prompt(case, include_oracle=False):
    return (
        "Explain this Python algorithm in English. Use three lines: SUMMARY: <what it returns "
        "and how>, TIME: O(...), SPACE: O(...). Give worst-case time and auxiliary space, "
        "excluding returned output. Assume unit-cost arithmetic and average O(1) hash lookups. "
        + case.prompt
        + "\n"
        + case.metadata["snippet"]
    )


def rouge_l(a, b):
    x, y = [re.findall(r"\w+", text.lower()) for text in (a, b)]
    prev = [0] * (len(y) + 1)
    for word in x:
        cur = [0]
        for j, other in enumerate(y):
            cur.append(prev[j] + 1 if word == other else max(prev[j + 1], cur[-1]))
        prev = cur
    return 2 * prev[-1] / max(1, len(x) + len(y))


def score(case, pred):
    fields = {
        k.lower(): v.strip()
        for k, v in re.findall(
            r"^(SUMMARY|TIME|SPACE):[ \t]*(.*)$", pred.raw_output, re.I | re.M
        )
    }
    pred.parsed = fields

    def norm(s):
        return (
            re.sub(r"\s+", "", s.lower())
            .replace("**", "^")
            .replace("*", "")
            .replace("²", "^2")
        )

    metrics = {
        k + "_accuracy": float(norm(fields.get(k, "")) == norm(case.expected[k]))
        for k in ("time", "space")
    }
    metrics["rouge_l"] = rouge_l(fields.get("summary", ""), case.expected["summary"])
    passed = metrics["rouge_l"] >= 0.25 and all(
        metrics[k + "_accuracy"] for k in ("time", "space")
    )
    return CaseResult(
        case_id=case.case_id,
        model_name=pred.model_name,
        task="T5",
        metrics=metrics,
        passed=passed,
    )
