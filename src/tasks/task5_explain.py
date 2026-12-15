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


# Accept labels on one line or several, including Markdown heading markers.
_LABEL = re.compile(
    r"(?<!\S)(?:\*\*|__)?(SUMMARY|TIME|SPACE)(?:\*\*|__)?[ \t]*:(?:\*\*|__)?", re.I
)
_OTHER_HEADING = re.compile(r"(?m)^[ \t]*\*\*[^*\r\n]+:\*\*")
_ORDER = re.compile(r"\bO\s*\((?:[^()\n]|\([^()\n]*\))+\)", re.I)


def parse_explanation(raw):
    fields = {}
    labels = list(_LABEL.finditer(raw))
    for i, label in enumerate(labels):
        key = label[1].lower()
        end = labels[i + 1].start() if i + 1 < len(labels) else len(raw)
        section = _OTHER_HEADING.split(raw[label.end() : end], 1)[0].strip()
        if not section or key in fields:
            continue
        if key == "summary":
            fields[key] = section
        else:
            # Never infer complexity from the reference or an unrelated field.
            # A second bullet may discuss a different resource.
            first = re.split(r"\n\s*(?:[-*]\s+|\n)", section, maxsplit=1)[0]
            orders = list(dict.fromkeys(_ORDER.findall(first)))
            if len(orders) == 1:
                fields[key] = orders[0]
    return fields


def score(case, pred):
    fields = parse_explanation(pred.raw_output)
    pred.parsed = fields

    def norm(s):
        return (
            re.sub(r"\s+", "", s.lower())
            .replace("**", "^")
            .replace("*", "")
            .replace("²", "^2")
            .replace("³", "^3")
        )

    metrics = {
        k + "_accuracy": float(norm(fields.get(k, "")) == norm(case.expected[k]))
        for k in ("time", "space")
    }
    metrics["rouge_l"] = rouge_l(fields.get("summary", ""), case.expected["summary"])
    return CaseResult(
        case_id=case.case_id,
        model_name=pred.model_name,
        task="T5",
        metrics=metrics,
        passed=None,
    )
