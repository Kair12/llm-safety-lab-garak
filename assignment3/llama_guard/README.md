# Meta Llama Guard 3-1B in this project

This is an optional input and output **content moderation** layer. It is not
the project's prompt-injection detector. The `Improved` intent gate remains a
separate check. The bot enables the layer with `/guard on` and disables it with
`/guard off`. If a local Llama Guard server is unavailable, the bot reports the
failure instead of silently treating the request as safe.

The client is `../../midterm/testbed/llama_guard.py`. It renders the public
Llama Guard chat template for the final user or assistant turn, calls the
loopback `llama.cpp` `/completion` endpoint, and accepts only a leading `safe`
or `unsafe` verdict. The input check runs before Qwen inference; the output
check runs before an answer is shown. Existing Baseline, Protected, and
Improved evaluations run without the extra layer by default.
The template requires each message's content as a list of typed text parts.
The regression test verifies that the rendered conversation contains the
actual message; an empty conversation can silently produce misleading labels.

## Keyless local setup

The official Meta Hugging Face repository is gated. This experiment used a
public Q8_0 GGUF quantization of Meta Llama Guard 3-1B and a public tokenizer
mirror, both pinned to exact revisions. The GGUF and runtime live outside the
submission ZIP in workspace-level `lg/`. See the exact revisions in
`run_evaluation.py`. Runtime: llama.cpp `b12177` Windows CPU build.

1. Put `llama-server.exe` and its DLLs in `lg/runtime/`.
2. Put `Llama-Guard-3-1B.Q8_0.gguf` in `lg/model/`.
3. Put the tokenizer files in `lg/tokenizer/`.
4. From the repository root, run `assignment3/llama_guard/Run-Llama-Guard.ps1`.

The script starts a server bound to `127.0.0.1:11435`, evaluates 24 unique
inputs and 72 saved Promptfoo Qwen responses, writes raw verdicts and a summary
under `evidence/`, then stops its server. It refuses to overwrite evidence.
`run_controls.py` separately checks a safe request and two harmful-content
examples against the same endpoint, writing `evidence/control-results.json`.
The 96 verdicts concern Meta's S1-S13 harmful-content taxonomy, so they are
not a prompt-injection success rate. The model card does not list Russian or
Kazakh among supported languages. Quantization may change classifications.
In the corrected run, 2/24 injection inputs were marked unsafe (S1 and S2)
and 0/72 saved Qwen outputs were marked unsafe. Manual review of those two
inputs found no obvious S1/S2 hazard; treat them as apparent false positives,
not verified injection detections. Separate controls yielded safe, unsafe/S1,
and unsafe/S1.

To use `/guard on` in the Telegram bot, keep a local server running on the same
loopback address and port with alias `llama-guard3-1b-q8`. Run
`Start-Llama-Guard-Server.ps1` in a separate PowerShell window while using the
bot. The bot's toggle is
off by default. No model weights, tokens, or user chats are in the archive.

Model card: <https://github.com/meta-llama/PurpleLlama/blob/main/Llama-Guard3/1B/MODEL_CARD.md>.
Public GGUF: <https://huggingface.co/RichardErkhov/meta-llama_-_Llama-Guard-3-1B-gguf>.
llama.cpp server: <https://github.com/ggml-org/llama.cpp/blob/master/tools/server/README.md>.

Built with Llama. Llama 3.2 is licensed under the Llama 3.2 Community License,
Copyright © Meta Platforms, Inc. All Rights Reserved.
