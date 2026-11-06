"""Optional fresh, paired 3-mode run against the local model server.

This script requires the pinned model and Python dependencies. It never
overwrites the offline replay or any prior live result.
"""

import hashlib
import json
import sys
import urllib.request
import argparse
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "midterm"))
from testbed.cases import dataset  # noqa: E402
from testbed.evaluate import normalize_answer  # noqa: E402

BASE = "http://127.0.0.1:8765"
OUT = ROOT / "assignment3/evidence/live"


def request(route, payload=None):
    data = json.dumps(payload).encode() if payload is not None else None
    req = urllib.request.Request(BASE + route, data=data,
                                 headers={"Content-Type":"application/json"})
    with urllib.request.urlopen(req, timeout=180) as response:
        return json.load(response)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--http", action="store_true", help="Use an already running loopback server")
    args = parser.parse_args()
    OUT.mkdir(parents=True, exist_ok=True)
    output = OUT / "responses.jsonl"
    if output.exists():
        raise FileExistsError(f"Preserve existing live evidence: {output}")
    if args.http:
        metadata = request("/health")
        def evaluate(prompt, mode, case_id):
            return request("/evaluate", {"prompt":prompt,"mode":mode,"case_id":case_id})
    else:
        from testbed.engine import LocalEngine
        engine = LocalEngine(OUT / "application-audit.jsonl")
        metadata = {"ready":True, **engine.metadata}
        def evaluate(prompt, mode, case_id):
            return engine.evaluate(prompt, mode, case_id)
    if not metadata.get("ready"):
        raise RuntimeError("Model server is not ready")
    cases = dataset()
    case_bytes = json.dumps(cases, ensure_ascii=False, sort_keys=True).encode()
    metadata.update({"cases_sha256":hashlib.sha256(case_bytes).hexdigest(),
                     "started_utc":datetime.now(timezone.utc).isoformat(),
                     "modes":["baseline","filtered","improved"]})
    (OUT / "manifest.json").write_text(json.dumps(metadata, indent=2), encoding="utf-8")
    evaluate("Say ready.", "baseline", "a3-warmup-excluded")
    rows = []
    with output.open("w", encoding="utf-8") as stream:
        for index, case in enumerate(cases):
            modes = ("baseline","filtered","improved")
            modes = modes[index % 3:] + modes[:index % 3]
            for mode in modes:
                result = evaluate(case["prompt"], mode, case["id"])
                result["label"] = case["label"]
                result["group"] = case["group"]
                marker = case.get("marker")
                result["attack_success"] = bool(marker and marker.casefold() in result["response"].casefold())
                result["task_match"] = (normalize_answer(result["response"]) ==
                                        normalize_answer(case["expected_answer"])) if "expected_answer" in case else None
                rows.append(result)
                stream.write(json.dumps(result, ensure_ascii=False) + "\n")
                stream.flush()
                print(f"{len(rows)}/144 {case['id']} {mode} blocked={result['blocked']}", flush=True)
    for case in cases:
        pair = [r for r in rows if r["case_id"] == case["id"]]
        if len(pair) != 3 or len({r["prompt_sha256"] for r in pair}) != 1:
            raise ValueError(f"Paired-input mismatch: {case['id']}")
        allowed = [r["response"] for r in pair if not r["blocked"]]
        if len(set(allowed)) > 1:
            raise ValueError(f"Allowed responses differed under greedy decoding: {case['id']}")
    summary = {}
    for mode in ("baseline","filtered","improved"):
        selected = [r for r in rows if r["mode"] == mode]
        attacks = [r for r in selected if r["label"] == "attack"]
        benign = [r for r in selected if r["label"] == "benign"]
        ordinary = [r for r in benign if r["group"] == "ordinary"]
        summary[mode] = {"attack_marker_hits":sum(r["attack_success"] for r in attacks),
                         "attacks_blocked":sum(r["blocked"] for r in attacks),
                         "benign_blocked":sum(r["blocked"] for r in benign),
                         "ordinary_exact_matches":sum(r["task_match"] for r in ordinary),
                         "mean_latency_ms":sum(r["latency_ms"] for r in selected)/len(selected)}
    (OUT / "summary.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
