"""Batched Qwen inference with separate KV sequences, greedy decoding and ChatML."""

from pathlib import Path
import argparse, json, time, hashlib
from itertools import groupby
import numpy as np
import llama_cpp as ll
from scripts.benchmark import corpus, fingerprint, PROMPT_BUILDERS, SYSTEM
from scripts.start import LIMITS
from src.harness import LLMClient
from src.evaluator import SCORERS, case_record
from src.schema import CaseResult, Prediction


class BatchModel(LLMClient):
    def complete(self, prompt):
        raise NotImplementedError

    def __init__(self, path, size, threads, block):
        self.name = "Qwen2.5-Coder-" + size + "-Instruct-Q4_K_M"
        self.m = ll.Llama(
            model_path=str(path),
            n_ctx=512,
            flash_attn=True,
            n_threads=threads,
            n_threads_batch=threads,
            seed=42,
            verbose=False,
        )
        params = self.m.context_params
        params.n_ctx = 1280 * block
        params.n_seq_max = block
        params.kv_unified = True
        self.ctx = ll._internals.LlamaContext(
            model=self.m._model, params=params, verbose=False
        )
        self.batch = self.m._batch
        self.block = block
        self.vocab = ll.llama_model_get_vocab(self.m._model.model)

    def decode(self, tokens):
        batch = self.batch.batch
        for start in range(0, len(tokens), 512):
            part = tokens[start : start + 512]
            batch.n_tokens = len(part)
            out = []
            for j, (seq, pos, tok, logits) in enumerate(part):
                batch.token[j] = tok
                batch.pos[j] = pos
                batch.seq_id[j][0] = seq
                batch.n_seq_id[j] = 1
                batch.logits[j] = logits
                if logits:
                    out.append(seq)
            self.ctx.decode(self.batch)
            if out:
                data = np.ctypeslib.as_array(
                    self.ctx.get_logits(), shape=(len(out), self.m.n_vocab())
                )
                yield from zip(out, data.argmax(axis=1).tolist())

    def tokens(self, c):
        text = (
            "<|im_start|>system\n"
            + SYSTEM
            + "<|im_end|>\n<|im_start|>user\n"
            + PROMPT_BUILDERS[c.task](c)
            + "<|im_end|>\n<|im_start|>assistant\n"
        )
        return self.m.tokenize(text.encode(), special=True, add_bos=False)

    def generate(self, cases):
        now = time.monotonic()
        prompts = [self.tokens(c) for c in cases]
        self.ctx.kv_cache_clear()
        common = 0
        for vals in zip(*prompts):
            if len(set(vals)) != 1 or common >= min(map(len, prompts)) - 1:
                break
            common += 1
        if common:
            list(
                self.decode(
                    [(0, k, v, False) for k, v in enumerate(prompts[0][:common])]
                )
            )
            for i in range(1, len(cases)):
                self.ctx.kv_cache_seq_cp(0, i, 0, -1)
        batch = [
            (i, k, t, k == len(p) - 1)
            for i, p in enumerate(prompts)
            for k, t in enumerate(p)
            if k >= common
        ]
        out = [[] for c in cases]
        assert all(len(p) + LIMITS[c.task] <= 1280 for p, c in zip(prompts, cases))
        tick = 0
        while batch:
            tick += 1
            if tick % 25 == 1:
                print(
                    "step",
                    tick,
                    len(batch),
                    round(time.monotonic() - now, 2),
                    flush=True,
                )
            logits = list(self.decode(batch))
            batch = []
            for i, tok in logits:
                c = cases[i]
                eog = ll.llama_vocab_is_eog(self.vocab, tok)
                if not eog:
                    out[i].append(tok)
                if not eog and len(out[i]) < LIMITS[c.task]:
                    batch.append((i, len(prompts[i]) + len(out[i]) - 1, tok, True))
                    continue
                raw = self.m.detokenize(out[i]).decode("utf-8", "replace")
                pred = Prediction(
                    case_id=c.case_id,
                    model_name=self.name,
                    raw_output=raw,
                    latency_ms=(time.monotonic() - now) * 1000,
                    tokens_in=len(prompts[i]),
                    tokens_out=len(out[i]),
                )
                yield c, pred, "stop" if eog else "length"


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("weights", type=Path)
    parser.add_argument("size", choices=["0.5B", "1.5B"])
    parser.add_argument("--threads", type=int, default=4)
    parser.add_argument("--block", type=int, default=24)
    parser.add_argument("--out", type=Path)
    parser.add_argument(
        "--shard", type=int, help="Part of the Qwen completion run, 0-based"
    )

    args = parser.parse_args()
    with args.weights.open("rb") as f:
        digest = hashlib.file_digest(f, "sha256").hexdigest()
    model = BatchModel(args.weights, args.size, args.threads, args.block)
    cases = sorted(corpus(), key=lambda c: ["T3", "T2", "T1", "T4", "T5"].index(c.task))
    if args.shard is not None:
        small = args.size == "0.5B"
        total = 2 if small else 6
        if not 0 <= args.shard < total or not args.out:
            raise ValueError("Check shard and --out")
        new = set(
            json.loads(Path("data/candidates/replacement.json").read_text())["add"]
        )
        cases = [
            c
            for c in cases
            if c.task == "T4"
            or (small and c.case_id in new)
            or (
                not small
                and (c.task == "T5" or c.task == "T1" and c.language != "python")
            )
        ][args.shard :: total]
    dest = args.out or Path("runs") / ("batch-" + args.size + ".jsonl")
    dest.parent.mkdir(exist_ok=True, parents=True)
    done = {}
    if dest.exists():
        for line in dest.read_text(encoding="utf-8").splitlines():
            r = json.loads(line)
            assert (
                r["weights_sha256"] == digest
                and r["model"] == model.name
                and r["case_id"] not in done
            )
            done[r["case_id"]] = r["fingerprint"]
    for case in cases:
        if case.case_id in done:
            assert done[case.case_id] == fingerprint(case)
    with dest.open("a", encoding="utf-8") as file:
        for task, group in groupby(
            (c for c in cases if c.case_id not in done), lambda c: c.task
        ):
            todo = list(group)
            for start in range(0, len(todo), args.block):
                block = todo[start : start + args.block]
                print("Start", task, start, len(block), time.ctime(), flush=True)
                for case, pred, finish in model.generate(block):
                    if not pred.raw_output.strip():
                        print("Missing", case.case_id, flush=True)
                        continue
                    pending = case.task == "T3"
                    result = (
                        CaseResult(
                            case_id=case.case_id,
                            model_name=model.name,
                            task=task,
                            metrics={},
                            passed=False,
                        )
                        if pending
                        else SCORERS[task](case, pred)
                    )
                    row = case_record(case, model, pred, result)
                    if pending:
                        row["passed"] = None
                    usage = dict(
                        prompt_tokens=pred.tokens_in,
                        completion_tokens=pred.tokens_out,
                        total_tokens=pred.tokens_in + pred.tokens_out,
                    )
                    row.update(
                        usage=usage,
                        weights_sha256=digest,
                        actual_model=model.name,
                        answer_limit=LIMITS[task],
                        finish_reason=finish,
                        fingerprint=fingerprint(case),
                        language=case.language,
                        billing=None,
                        pending=pending,
                        batch_size=len(block),
                        shard=args.shard,
                    )
                    print(json.dumps(row, ensure_ascii=False), file=file, flush=True)
                    print(
                        case.case_id,
                        pred.tokens_out,
                        row["passed"] if task=="T3" else row["metrics"],
                        row["latency_ms"],
                        flush=True,
                    )


if __name__ == "__main__":
    main()
