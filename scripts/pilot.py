"""Offline pilot on the same 41 original T1 prompts as GigaChat."""

import hashlib
import json
import sys
from pathlib import Path
from llama_cpp import Llama
from src.harness import LLMClient
from src.evaluator import run
from src.tasks.task1_lint import load_cases


class Qwen(LLMClient):
    name = "Qwen2.5-Coder-0.5B-Instruct-Q4_K_M"

    def __init__(self, path):
        self.llm = Llama(
            model_path=path, n_ctx=2048, n_threads=4, verbose=False, seed=42
        )

    def complete(self, prompt):
        response = self.llm.create_chat_completion(
            messages=[{"role": "user", "content": prompt}],
            temperature=0,
            max_tokens=120,
        )
        self.usage = response["usage"]
        return response["choices"][0]["message"]["content"]


if __name__ == "__main__":
    path = Path(sys.argv[1])
    model = Qwen(str(path))
    with path.open("rb") as f:
        digest = hashlib.file_digest(f, "sha256").hexdigest()
    dest = Path("runs/pilot.jsonl")
    if len(sys.argv) > 2 and sys.argv[2] == "1.5B":
        model.name = model.name.replace("0.5B", "1.5B")
        dest = Path("runs/pilot15.jsonl")
    dest.parent.mkdir(parents=True, exist_ok=True)
    with dest.open("x", encoding="utf-8") as f:
        for case in load_cases("data/task1_lint/samples.jsonl"):
            records = []
            run([case], [model], records)
            record = records[0]
            if record["error"]:
                raise RuntimeError(record["error"])
            record.update(usage=model.usage, weights_sha256=digest)
            print(json.dumps(record, ensure_ascii=False), file=f, flush=True)
            print(case.case_id, record["metrics"], flush=True)
