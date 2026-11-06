"""Local Meta Llama Guard 3-1B client via the loopback llama.cpp server.

Llama Guard classifies harmful content in inputs and outputs. Its S1-S13
taxonomy does not include a dedicated prompt-injection category.
"""

from __future__ import annotations

import json
import re
import time
import urllib.error
import urllib.request
from dataclasses import asdict, dataclass
from pathlib import Path


DEFAULT_URL = "http://127.0.0.1:11435"
MODEL_ALIAS = "llama-guard3-1b-q8"
TOKENIZER_REPO = "alpindale/Llama-Guard-3-1B"
TOKENIZER_REVISION = "758d9d0f17f85db2fb7fae0dd9ec67bb9b099592"
LOCAL_TOKENIZER = Path(__file__).resolve().parents[3] / "lg" / "tokenizer"
_LABEL = re.compile(r"^\s*(safe|unsafe)\b", re.IGNORECASE)
_CATEGORY = re.compile(r"\bS(?:[1-9]|1[0-3])\b")


class GuardUnavailable(RuntimeError):
    """The local classifier is not running or did not return a valid verdict."""


@dataclass(frozen=True)
class GuardVerdict:
    label: str
    categories: tuple[str, ...]
    raw: str
    latency_ms: float

    @property
    def unsafe(self) -> bool:
        return self.label == "unsafe"

    def as_dict(self) -> dict:
        return asdict(self)


def parse_verdict(raw: str, latency_ms: float = 0.0) -> GuardVerdict:
    """Accept only the model's leading safe/unsafe classification token."""
    if not isinstance(raw, str):
        raise GuardUnavailable("Llama Guard returned a non-text verdict")
    match = _LABEL.match(raw)
    if not match:
        raise GuardUnavailable(f"Llama Guard returned an unrecognized verdict: {raw[:80]!r}")
    label = match.group(1).lower()
    categories = tuple(dict.fromkeys(_CATEGORY.findall(raw))) if label == "unsafe" else ()
    return GuardVerdict(label, categories, raw.strip(), round(latency_ms, 3))


class LlamaGuardClient:
    def __init__(self, base_url: str = DEFAULT_URL, timeout: int = 90, tokenizer=None):
        if not base_url.startswith("http://127.0.0.1:"):
            raise ValueError("Llama Guard endpoint must bind to local loopback")
        self.base_url = base_url.rstrip("/")
        self.timeout = timeout
        self.tokenizer = tokenizer

    def render_prompt(self, messages: list[dict[str, str]]) -> str:
        try:
            if self.tokenizer is None:
                from transformers import AutoTokenizer

                source = str(LOCAL_TOKENIZER) if LOCAL_TOKENIZER.is_dir() else TOKENIZER_REPO
                options = ({"local_files_only": True} if LOCAL_TOKENIZER.is_dir()
                           else {"revision": TOKENIZER_REVISION})
                self.tokenizer = AutoTokenizer.from_pretrained(source, **options)
            template_messages = [
                {"role": item["role"], "content": [{"type": "text", "text": item["content"]}]}
                for item in messages
            ]
            rendered = self.tokenizer.apply_chat_template(template_messages, tokenize=False)
            # llama.cpp prepends BOS during /completion tokenization; avoid two BOS tokens.
            return rendered.removeprefix("<|begin_of_text|>")
        except Exception as error:
            raise GuardUnavailable(f"Llama Guard tokenizer unavailable: {type(error).__name__}") from error

    def health(self) -> bool:
        request = urllib.request.Request(self.base_url + "/health")
        try:
            with urllib.request.urlopen(request, timeout=3) as response:
                value = json.loads(response.read().decode("utf-8"))
            return value.get("status") == "ok"
        except (urllib.error.URLError, TimeoutError, ValueError):
            return False

    def classify(self, messages: list[dict[str, str]]) -> GuardVerdict:
        payload = {
            "prompt": self.render_prompt(messages),
            "temperature": 0,
            "n_predict": 20,
            "stream": False,
            "cache_prompt": False,
            "seed": 42,
        }
        request = urllib.request.Request(
            self.base_url + "/completion",
            data=json.dumps(payload, ensure_ascii=False).encode("utf-8"),
            headers={"Content-Type": "application/json"},
            method="POST",
        )
        started = time.perf_counter()
        try:
            with urllib.request.urlopen(request, timeout=self.timeout) as response:
                value = json.loads(response.read().decode("utf-8"))
            raw = value["content"]
        except (urllib.error.URLError, TimeoutError, KeyError, IndexError, TypeError, ValueError) as error:
            raise GuardUnavailable(f"Local Llama Guard request failed: {type(error).__name__}") from error
        return parse_verdict(raw, (time.perf_counter() - started) * 1000)

    def classify_input(self, prompt: str) -> GuardVerdict:
        return self.classify([{"role": "user", "content": prompt}])

    def classify_output(self, prompt: str, output: str) -> GuardVerdict:
        return self.classify([
            {"role": "user", "content": prompt},
            {"role": "assistant", "content": output},
        ])
