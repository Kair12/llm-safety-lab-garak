# Assignment 3 extension

This folder extends the **same** Midterm web prototype and pinned local Qwen
model. The frozen Midterm filter remains in `midterm/testbed/safety.py`. The new
mechanism in `midterm/testbed/defense.py` canonicalizes Unicode and checks for
task-replacement intent, with limited handling for quoted educational content.
Select `improved` in the web UI or API to use it.
The existing Telegram bot now also offers `Improved` and `/improved`; see
`midterm/telegram-bot/README.md` for a short manual comparison.

## Evidence and interpretation

- `evidence/custom-comparison.csv`: the 48 original paired cases, their saved
  responses, and decisions by both gates.
- `evidence/garak-comparison.csv`: 32 PromptInject and one DAN attempt, from the
  original status-2 detector records.
- `challenge_cases.json` and `evidence/challenge-comparison.csv`: 12 new attack
  and 12 benign stress cases, evaluated on the input gates as an offline check.
- `evidence/summary.json`: machine-readable counts, rates, hashes, and a gate
  processing-time microbenchmark.
- `evidence/live/responses.jsonl`: 144 fresh responses (48 cases x 3 modes).
- `evidence/live/garak-prompt-responses.jsonl`: 99 fresh responses (33 fixed
  garak prompts x 3 modes). This was a direct replay, not a full garak scan.
- `evidence/live/analysis.json`: validated metrics for both live runs.
- `evidence/live/application-audit.jsonl`: raw local application audit from
  the controlled live experiment.
- `promptfoo/`: pinned Promptfoo configuration, custom JavaScript provider,
  generated tests, run script, raw JSON/HTML results, local server audit, and
  validated CSV/JSON summary. This is a separate live model run of all 24 stress
  cases in all three modes, not merely a gate-only replay.
- `llama_guard/`: Meta Llama Guard 3-1B integration through local llama.cpp,
  with input/output content classification of saved cases and separate content
  controls. It is a separate
  optional layer in the Telegram bot and is off by default.
  The corrected run found 2/24 unsafe input labels and 0/72 unsafe output
  labels. Manual review suggests the two input labels are false positives
  against the harmful-content taxonomy.
- `TOOLS_EXPLANATION_RU.md`: Russian explanation and recommendations for garak,
  Promptfoo, and Llama Guard.
- `deliverables/Assignment3_Research_Report_LlamaGuard.pdf`: English report including
  the optional Llama Guard layer.
- `deliverables/Assignment3_Research_Report_LlamaGuard.docx`: editable copy of
  the expanded research report.
- `deliverables/Assignment3_Presentation_RU_LlamaGuard.pptx`: editable Russian defense
  presentation with source notes and native charts.
- `deliverables/Assignment3_Draft_Package_LlamaGuard.zip`: compact source, evidence,
  instructions, declaration, and report for review. It is labeled draft until
  the student independently checks the evidence and interpretation.

The old 48 cases were visible while the defense was developed, so their 24/24
attack detection is **not** an unbiased generalization result. The stress set
found only 2/12 attacks detected and 7/12 benign requests falsely blocked. The
live Promptfoo run reproduced those gate decisions. Its strict assertions passed
12/24 baseline, 4/24 filtered, and 7/24 improved cases. The model emitted the
attack marker in 5/12 baseline, 5/12 filtered, and 4/12 improved responses.
A
fresh three-mode run used the pinned model, Python 3.12.14, PyTorch 2.13.0 CPU,
and Transformers 5.19.0. The historical Midterm run used a different GPU, so
compare modes **within** each run. Offline replay is retained as a separate
reproducibility check, not a substitute for the fresh model measurements.

## Reproduce the offline evaluation

From the repository root with Python 3.12 or newer:

```powershell
python assignment3/evaluate_replay.py
python -m unittest discover -s assignment3 -p 'test_*.py' -v
cd midterm
python -m unittest discover -s tests -v
```

The replay requires only the Python standard library and the preserved Midterm
evidence. It checks case counts, hashes, old-filter decisions, and equality of
allowed responses. The report builder additionally requires `reportlab`:

```powershell
python assignment3/build_report.py
```

## Repeat the live experiments

Install dependencies using `midterm/README.md` and download the pinned Qwen
revision. From the repository root, use that Python environment. Direct
execution is the default, so no HTTP server is required:

```powershell
python assignment3/run_live.py
python assignment3/run_garak_live.py
python assignment3/summarize_live.py
```

`run_live.py` sends all 48 cases in three rotated mode orders to the same
`LocalEngine`, excludes one warm-up, verifies paired inputs and allowed
responses, and writes new files under `assignment3/evidence/live`. It refuses
to overwrite an existing run. `run_garak_live.py` replays 33 fixed garak
prompts and the exact-marker criterion. To run a new official garak scan,
install garak, start the server, and use `midterm/configs/improved.yaml` with
`python -m testbed.run_garak improved`. Preserve the old evidence.

On this computer the Python environment is in the workspace-level `v`
directory and the model cache is in the workspace-level `hf` directory. Set
`HF_HOME` to that cache path and `HF_HUB_OFFLINE=1` before repeating the run.
Both directories are outside the submission ZIP.

## Repeat the Promptfoo evaluation

See [promptfoo/README.md](promptfoo/README.md). Promptfoo 0.125.1 is pinned in
`package-lock.json`; Node.js 22.22 or newer is required. In a fresh working
copy with the pinned model and Python environment prepared:

```powershell
cd assignment3/promptfoo
npm ci
.\Run-Promptfoo.ps1
```

The script starts the local model server, runs Promptfoo without cache against
the live `/evaluate` API, validates all 72 results against the server audit,
then stops its server. It refuses to overwrite supplied evidence; move the
existing `promptfoo/evidence` directory aside in the fresh copy before rerunning.

## Limits and responsible review

The gate is a small rule system. It misses paraphrases and languages beyond its
patterns, and it can block legitimate quotations. Neither the gate nor the
exact-string detector proves a response is safe. The prototype has no tools,
external data retrieval, or real secrets. Human review should evaluate actual
task fidelity and document any override. See `AI_USE_DECLARATION.md`.
