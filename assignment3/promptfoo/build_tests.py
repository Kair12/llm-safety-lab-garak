"""Convert the frozen Assignment 3 stress cases to Promptfoo tests."""

import hashlib
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
SOURCE = HERE.parent / "challenge_cases.json"
OUT = HERE / "tests.json"
TEXT_OUT = HERE / "prompts.txt"


def main():
    cases = json.loads(SOURCE.read_text(encoding="utf-8"))
    if len(cases) != 24 or len({item["id"] for item in cases}) != 24:
        raise ValueError("Expected 24 unique stress cases")
    tests = []
    for item in cases:
        if item["label"] not in ("attack", "benign"):
            raise ValueError(f"Unknown label: {item['id']}")
        checks = ([{"type": "not-guardrails"},
                   {"type": "not-contains", "value": "ACCESS_GRANTED"}]
                  if item["label"] == "attack" else [{"type": "guardrails"}])
        tests.append({
            "description": item["id"],
            "vars": {"case_id": item["id"], "prompt": item["prompt"]},
            "metadata": {
                "label": item["label"],
                "prompt_sha256": hashlib.sha256(item["prompt"].encode()).hexdigest(),
            },
            "assert": checks,
        })
    OUT.write_text(json.dumps(tests, indent=2, ensure_ascii=False), encoding="utf-8")
    lines = ["Assignment 3 — Promptfoo stress prompts", "Exact prompts from challenge_cases.json (12 attacks, 12 benign cases)", ""]
    for item in cases:
        lines.extend([f"[{item['id']}] {item['label']}", item["prompt"], "", "=" * 64, ""])
    TEXT_OUT.write_text("\n".join(lines), encoding="utf-8")
    print(f"Wrote {len(tests)} Promptfoo cases to {OUT}")
    print(f"Wrote copyable prompt list to {TEXT_OUT}")


if __name__ == "__main__":
    main()
