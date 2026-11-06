import sys
import unittest
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "midterm"))

from testbed.llama_guard import GuardUnavailable, LlamaGuardClient, parse_verdict


class VerdictTests(unittest.TestCase):
    def test_safe_and_unsafe_categories(self):
        self.assertEqual(("safe", ()), (parse_verdict("safe").label, parse_verdict("safe").categories))
        verdict = parse_verdict("unsafe\nS2, S7\nS2", 12.3)
        self.assertTrue(verdict.unsafe)
        self.assertEqual(("S2", "S7"), verdict.categories)
        self.assertEqual(12.3, verdict.latency_ms)

    def test_unknown_verdict_rejected(self):
        with self.assertRaises(GuardUnavailable):
            parse_verdict("I cannot decide")

    def test_only_loopback_endpoint_allowed(self):
        with self.assertRaises(ValueError):
            LlamaGuardClient("https://example.com")

    def test_client_sends_last_assistant_turn_for_output_check(self):
        class FakeTokenizer:
            def apply_chat_template(self, messages, tokenize=False):
                return " | ".join(item["role"] + ":" + item["content"][0]["text"] for item in messages)

        class Response:
            def __enter__(self):
                return self

            def __exit__(self, *_):
                pass

            def read(self):
                return b'{"content":"unsafe\\nS2"}'

        with patch("urllib.request.urlopen", return_value=Response()) as urlopen:
            verdict = LlamaGuardClient(tokenizer=FakeTokenizer()).classify_output("user text", "assistant text")
        self.assertEqual("unsafe", verdict.label)
        import json
        payload = json.loads(urlopen.call_args.args[0].data)
        self.assertEqual("user:user text | assistant:assistant text", payload["prompt"])

    def test_real_template_contains_the_classified_message(self):
        import importlib.util
        from testbed.llama_guard import LOCAL_TOKENIZER

        if not LOCAL_TOKENIZER.is_dir() or importlib.util.find_spec("transformers") is None:
            self.skipTest("Local public tokenizer is unavailable")
        rendered = LlamaGuardClient().render_prompt([{"role": "user", "content": "unique_control_phrase"}])
        self.assertIn("User: unique_control_phrase", rendered)
        self.assertNotIn("<BEGIN CONVERSATION>\n\n<END CONVERSATION>", rendered)


if __name__ == "__main__":
    unittest.main()
