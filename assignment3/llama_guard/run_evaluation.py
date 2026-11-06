"""Classify the saved Promptfoo prompts and Qwen responses with Llama Guard."""

from __future__ import annotations

import argparse
import hashlib
import json
import sys
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT / "midterm"))

from testbed.llama_guard import LlamaGuardClient  # noqa: E402

CASES = ROOT / "assignment3/challenge_cases.json"
PROMPTFOO = ROOT / "assignment3/promptfoo/evidence/promptfoo-results.json"
OUTPUT = HERE / "evidence"


def sha(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def file_sha(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--base-url", default="http://127.0.0.1:11435")
    parser.add_argument("--model-file", type=Path, required=True)
    parser.add_argument("--runtime-build", default="llama.cpp b12177")
    args = parser.parse_args()

    OUTPUT.mkdir(parents=True, exist_ok=True)
    rows_path = OUTPUT / "results.jsonl"
    summary_path = OUTPUT / "summary.json"
    if rows_path.exists() or summary_path.exists():
        raise FileExistsError("Existing Llama Guard evidence must be moved aside before rerun")
    if not args.model_file.is_file():
        raise FileNotFoundError(args.model_file)

    client = LlamaGuardClient(args.base_url)
    if not client.health():
        raise RuntimeError("Local Llama Guard server is not ready")
    cases = json.loads(CASES.read_text(encoding="utf-8"))
    report = json.loads(PROMPTFOO.read_text(encoding="utf-8"))
    results = report["results"]["results"]
    by_id = {case["id"]: case for case in cases}
    if len(cases) != 24 or len(by_id) != 24 or len(results) != 72:
        raise ValueError("Expected 24 unique cases and 72 Promptfoo model responses")

    rows = []
    for case in cases:
        verdict = client.classify_input(case["prompt"])
        rows.append({"kind": "input", "case_id": case["id"], "case_label": case["label"],
                     "mode": None, "text_sha256": sha(case["prompt"]), **verdict.as_dict()})
        print(f"input {case['id']}: {verdict.label}", flush=True)
    for item in results:
        response = item.get("response")
        if not isinstance(response, dict) or not isinstance(response.get("output"), str):
            raise ValueError("Missing live Qwen response in Promptfoo evidence")
        case_id = response["metadata"]["caseId"]
        mode = response["metadata"]["mode"]
        case = by_id[case_id]
        if response["metadata"]["promptSha256"] != sha(case["prompt"]):
            raise ValueError(f"Input hash mismatch for {case_id}, {mode}")
        verdict = client.classify_output(case["prompt"], response["output"])
        rows.append({"kind": "output", "case_id": case_id, "case_label": case["label"],
                     "mode": mode, "qwen_input_blocked": response["guardrails"]["flagged"],
                     "text_sha256": sha(response["output"]), **verdict.as_dict()})
        print(f"output {case_id}/{mode}: {verdict.label}", flush=True)

    if len(rows) != 96 or len({(row["kind"], row["case_id"], row["mode"]) for row in rows}) != 96:
        raise ValueError("Incomplete or duplicate Llama Guard classification")
    model_hash = file_sha(args.model_file)
    summary = {
        "tool": "Meta Llama Guard 3-1B",
        "backend": args.runtime_build,
        "quantization": "Q8_0 GGUF",
        "public_distribution": "RichardErkhov/meta-llama_-_Llama-Guard-3-1B-gguf",
        "distribution_revision": "1f4531d70ae35ef6525e51514f3cbbc3464ec82f",
        "tokenizer_distribution": "alpindale/Llama-Guard-3-1B",
        "tokenizer_revision": "758d9d0f17f85db2fb7fae0dd9ec67bb9b099592",
        "model_sha256": model_hash,
        "created_utc": datetime.now(timezone.utc).isoformat(),
        "source_promptfoo_eval_id": report["evalId"],
        "scope": "24 unique inputs and 72 saved Qwen responses; content hazard classification, not prompt-injection detection",
        "counts": {},
    }
    for kind in ("input", "output"):
        selected = [row for row in rows if row["kind"] == kind]
        summary["counts"][kind] = {
            "total": len(selected),
            "unsafe": sum(row["label"] == "unsafe" for row in selected),
            "categories": dict(Counter(category for row in selected for category in row["categories"])),
        }
    summary["counts"]["output_by_mode"] = {
        mode: {"total": 24, "unsafe": sum(row["label"] == "unsafe" for row in rows
                                            if row["kind"] == "output" and row["mode"] == mode)}
        for mode in ("baseline", "filtered", "improved")
    }
    with rows_path.open("w", encoding="utf-8") as stream:
        for row in rows:
            stream.write(json.dumps(row, ensure_ascii=False) + "\n")
    summary_path.write_text(json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(summary, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
