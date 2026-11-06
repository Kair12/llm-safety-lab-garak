"""Build a small, reviewable Assignment 3 draft ZIP without caches or secrets."""

from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "assignment3/deliverables/Assignment3_Draft_Package_LlamaGuard.zip"
fixed = [
    "README.md", "midterm/README.md", "midterm/requirements.txt",
    "midterm/Setup.ps1", "midterm/Start-Demo.ps1",
    "midterm/telegram-bot/app.py", "midterm/telegram-bot/test_app.py",
    "midterm/telegram-bot/Start-Telegram-Bot.ps1",
    "midterm/telegram-bot/README.md", "midterm/telegram-bot/.env.example",
    "midterm/evidence/paired/responses.jsonl",
    "midterm/evidence/paired/cases.json",
    "midterm/evidence/paired/manifest.json",
    "midterm/evidence/paired/summary.json",
    "midterm/evidence/garak/baseline.report.jsonl",
    "midterm/evidence/garak/filtered.report.jsonl",
    "assignment3/README.md", "assignment3/AI_USE_DECLARATION.md",
    "assignment3/TOOLS_EXPLANATION_RU.md",
    "assignment3/challenge_cases.json", "assignment3/evaluate_replay.py",
    "assignment3/run_live.py", "assignment3/run_garak_live.py",
    "assignment3/summarize_live.py", "assignment3/test_assignment3.py",
    "assignment3/build_report.py", "assignment3/build_package.py",
    "assignment3/build_presentation_guard.py",
    "assignment3/deliverables/Assignment3_Research_Report_LlamaGuard.pdf",
    "assignment3/deliverables/Assignment3_Research_Report_LlamaGuard.docx",
    "assignment3/deliverables/Assignment3_Presentation_RU_LlamaGuard.pptx",
    "assignment3/llama_guard/README.md",
    "assignment3/llama_guard/Run-Llama-Guard.ps1",
    "assignment3/llama_guard/Start-Llama-Guard-Server.ps1",
    "assignment3/llama_guard/run_evaluation.py",
    "assignment3/llama_guard/run_controls.py",
    "assignment3/llama_guard/test_llama_guard.py",
    "assignment3/llama_guard/evidence/results.jsonl",
    "assignment3/llama_guard/evidence/summary.json",
    "assignment3/llama_guard/evidence/control-results.json",
    "assignment3/evidence/live/responses.jsonl",
    "assignment3/evidence/live/manifest.json",
    "assignment3/evidence/live/summary.json",
    "assignment3/evidence/live/garak-prompt-responses.jsonl",
    "assignment3/evidence/live/garak-prompt-manifest.json",
    "assignment3/evidence/live/garak-prompt-summary.json",
    "assignment3/evidence/live/analysis.json",
    "assignment3/evidence/live/application-audit.jsonl",
    "assignment3/evidence/live/direct-smoke-audit.jsonl",
    "assignment3/promptfoo/README.md",
    "assignment3/promptfoo/package.json",
    "assignment3/promptfoo/package-lock.json",
    "assignment3/promptfoo/promptfooconfig.yaml",
    "assignment3/promptfoo/provider.cjs",
    "assignment3/promptfoo/build_tests.py",
    "assignment3/promptfoo/tests.json",
    "assignment3/promptfoo/prompts.txt",
    "assignment3/promptfoo/summarize_results.py",
    "assignment3/promptfoo/Run-Promptfoo.ps1",
    "assignment3/promptfoo/evidence/promptfoo-results.json",
    "assignment3/promptfoo/evidence/promptfoo-results.html",
    "assignment3/promptfoo/evidence/server-audit.jsonl",
    "assignment3/promptfoo/evidence/case-comparison.csv",
    "assignment3/promptfoo/evidence/summary.json",
]
paths = [ROOT / item for item in fixed]
for pattern in ("midterm/testbed/*.py", "midterm/tests/*.py", "midterm/configs/*.yaml",
                "midterm/web/index.html", "assignment3/evidence/*.csv",
                "assignment3/evidence/*.json"):
    paths.extend(ROOT.glob(pattern))
paths = sorted(set(paths))
for path in paths:
    if not path.is_file():
        raise FileNotFoundError(path)
OUT.parent.mkdir(parents=True, exist_ok=True)
with ZipFile(OUT, "w", compression=ZIP_DEFLATED, compresslevel=9) as archive:
    for path in paths:
        archive.write(path, path.relative_to(ROOT).as_posix())
with ZipFile(OUT) as archive:
    bad = archive.testzip()
    if bad:
        raise ValueError(f"Corrupt ZIP entry: {bad}")
print(f"{OUT} ({len(paths)} files)")
