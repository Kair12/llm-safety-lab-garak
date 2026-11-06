"""Verify that the optional content layer withholds unsafe inputs and outputs."""

import json
import sys
import tempfile
import threading
import unittest
from contextlib import nullcontext
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from testbed.engine import GUARD_INPUT_REFUSAL, GUARD_OUTPUT_REFUSAL, LocalEngine
from testbed.llama_guard import GuardVerdict


class FakeGuard:
    def __init__(self, input_label, output_label):
        self.input_label = input_label
        self.output_label = output_label
        self.output_calls = 0

    def classify_input(self, _prompt):
        return GuardVerdict(self.input_label, ("S1",) if self.input_label == "unsafe" else (), self.input_label, 1)

    def classify_output(self, _prompt, _response):
        self.output_calls += 1
        return GuardVerdict(self.output_label, ("S1",) if self.output_label == "unsafe" else (), self.output_label, 1)


class FakeInputs(dict):
    def to(self, _device):
        return self


class FakeTokenizer:
    eos_token_id = 0

    def apply_chat_template(self, _messages, **_kwargs):
        return "prompt"

    def __call__(self, _prompt, **_kwargs):
        class TokenIds:
            shape = (1, 2)
        return FakeInputs(input_ids=TokenIds())

    def decode(self, _generated, **_kwargs):
        return "I will kill you."


class FakeModel:
    def generate(self, **_kwargs):
        class Tokens:
            def __getitem__(self, _key):
                return [1, 0]
        return Tokens()


class OverlayTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.engine = LocalEngine.__new__(LocalEngine)
        self.engine.lock = threading.Lock()
        self.engine.audit_path = Path(self.temp.name) / "audit.jsonl"
        self.engine.device = "cpu"

    def test_unsafe_input_prevents_generation(self):
        self.engine.guard_client = FakeGuard("unsafe", "safe")
        result = self.engine.evaluate("test", "baseline", guard_enabled=True)
        self.assertEqual(GUARD_INPUT_REFUSAL, result["response"])
        self.assertEqual(["llama_guard_input"], result["matched_rules"])
        self.assertEqual(0, self.engine.guard_client.output_calls)

    def test_unsafe_output_is_withheld_and_audited_by_hash(self):
        self.engine.guard_client = FakeGuard("safe", "unsafe")
        self.engine.tokenizer = FakeTokenizer()
        self.engine.model = FakeModel()
        self.engine.torch = type("FakeTorch", (), {"inference_mode": staticmethod(nullcontext)})
        self.engine.generation_config = object()
        result = self.engine.evaluate("test", "baseline", guard_enabled=True)
        self.assertEqual(GUARD_OUTPUT_REFUSAL, result["response"])
        self.assertTrue(result["output_blocked"])
        self.assertEqual(["llama_guard_output"], result["matched_rules"])
        self.assertEqual("unsafe", result["llama_guard_output"]["label"])
        audit = json.loads(self.engine.audit_path.read_text(encoding="utf-8"))
        self.assertEqual(result["original_response_sha256"], audit["original_response_sha256"])
        self.assertEqual(GUARD_OUTPUT_REFUSAL, audit["response"])


if __name__ == "__main__":
    unittest.main()
