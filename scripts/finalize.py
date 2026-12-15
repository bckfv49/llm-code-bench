"""Only rank models that completed exactly the same 500 cases."""

import argparse
import json
from pathlib import Path
from scripts.cloud import verify, PROVIDERS
from scripts.benchmark import corpus
from scripts.report import report


def panel(paths, dest, cases):
    result = {}
    for path in paths:
        raw = [
            json.loads(line) for line in path.read_text(encoding="utf-8").splitlines()
        ]
        model = raw[0]["model"]
        if model in result:
            raise ValueError(f"Дубль модели {model}")
        verify(path, model, cases)
        result[model] = {r["case_id"]: r for r in raw}
    report(paths, dest)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--top",
        nargs=4,
        type=Path,
        help="4 additional models selected independently before the run",
    )
    parser.add_argument("--input", type=Path, default=Path("runs"))
    args = parser.parse_args()
    cases = corpus()
    folder = args.input
    output = folder / "publish"
    output.mkdir(exist_ok=True, parents=True)
    cloud = [folder / (k + ".jsonl") for k in PROVIDERS]
    for path, (model, _) in zip(cloud, PROVIDERS.values()):
        verify(path, model, cases)
        (output / path.name).write_bytes(path.read_bytes())
    panel(cloud, output / "cloud.md", cases)
    local = [
        Path("results") / ("scored-" + size + ".jsonl") for size in ["0.5B", "1.5B"]
    ]
    if all(p.is_file() for p in local):
        panel([cloud[1], *local], output / "pilot.md", cases)
    if args.top:
        panel([*cloud, *args.top], output / "six.md", cases)


if __name__ == "__main__":
    main()
