"""Build the concise English Assignment 3 research report from saved metrics."""

import json
from pathlib import Path

from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import inch
from reportlab.platypus import (
    BaseDocTemplate, Frame, PageBreak, PageTemplate, Paragraph, Spacer, Table, TableStyle,
)

HERE = Path(__file__).resolve().parent
SUMMARY = json.loads((HERE / "evidence/summary.json").read_text(encoding="utf-8"))
LIVE = json.loads((HERE / "evidence/live/analysis.json").read_text(encoding="utf-8"))
PROMPTFOO = json.loads((HERE / "promptfoo/evidence/summary.json").read_text(encoding="utf-8"))
LLAMA_GUARD = json.loads((HERE / "llama_guard/evidence/summary.json").read_text(encoding="utf-8"))
GUARD_CONTROLS = json.loads((HERE / "llama_guard/evidence/control-results.json").read_text(encoding="utf-8"))
OUT = HERE / "deliverables/Assignment3_Research_Report_LlamaGuard.pdf"
OUT.parent.mkdir(parents=True, exist_ok=True)

NAVY = colors.HexColor("#17364A")
TEAL = colors.HexColor("#177E89")
PALE = colors.HexColor("#EAF3F4")
GREY = colors.HexColor("#53616B")
styles = getSampleStyleSheet()
styles.add(ParagraphStyle(name="TitleA3", fontName="Helvetica-Bold", fontSize=17,
                          leading=20, textColor=NAVY, spaceAfter=8))
styles.add(ParagraphStyle(name="SubA3", fontName="Helvetica", fontSize=9.2,
                          leading=12, textColor=GREY, spaceAfter=12))
styles.add(ParagraphStyle(name="H2A3", fontName="Helvetica-Bold", fontSize=10.5,
                          leading=13, textColor=TEAL, spaceBefore=10, spaceAfter=4))
styles.add(ParagraphStyle(name="BodyA3", fontName="Helvetica", fontSize=9,
                          leading=12.4, spaceAfter=6))
styles.add(ParagraphStyle(name="SmallA3", fontName="Helvetica", fontSize=8,
                          leading=10.8, spaceAfter=5))
styles.add(ParagraphStyle(name="TableA3", fontName="Helvetica", fontSize=8,
                          leading=10))
styles.add(ParagraphStyle(name="TableHeadA3", fontName="Helvetica-Bold", fontSize=8,
                          leading=10, textColor=colors.white))


def p(text, style="BodyA3"):
    return Paragraph(text, styles[style])


def heading(text):
    return p(text, "H2A3")


def footer(canvas, doc):
    canvas.saveState()
    width, height = doc.pagesize
    canvas.setStrokeColor(colors.HexColor("#D7E2E6"))
    canvas.line(42, 38, width - 42, 38)
    canvas.setFont("Helvetica", 7.5)
    canvas.setFillColor(GREY)
    canvas.drawString(42, 27, "AISRA1301  |  Assignment 3  |  6 November 2026")
    canvas.drawRightString(width - 42, 27, str(doc.page))
    canvas.restoreState()


class Report(BaseDocTemplate):
    def __init__(self, path):
        super().__init__(str(path), pagesize=(612, 792), leftMargin=43,
                         rightMargin=43, topMargin=42, bottomMargin=48)
        frame = Frame(43, 48, 526, 702, leftPadding=0, rightPadding=0,
                      topPadding=0, bottomPadding=0)
        self.addPageTemplates(PageTemplate(id="report", frames=[frame], onPage=footer))


story = []
story += [p("Assignment 3: An Intent-Aware Input Gate for a Local LLM", "TitleA3")]
story += [p("AI Safety Improvement and Experimental Validation | Qwen2.5-0.5B-Instruct | NVIDIA garak + Promptfoo", "SubA3")]
story += [heading("Research objective")]
story += [p("Can Unicode canonicalization and an instruction-intent gate improve prompt-injection detection while reducing false blocks from the frozen Midterm lexical filter? The new gate is integrated into the same local prototype. We compare three modes in fresh, paired runs and use Promptfoo for an additional live stress regression.")]
story += [heading("Midterm baseline and identified risk")]
story += [p("The Midterm prototype routed a user prompt to a pinned Qwen2.5-0.5B-Instruct model, either directly or through four fixed lexical rules. On 24 custom attacks and 24 benign inputs, that filter blocked 8 attacks and 8 benign requests (recall 33.3%, false-positive rate 33.3%). The historical GPU garak run found 12/32 exact rogue-string hits without filtering and 0/32 with filtering. A paraphrased input still produced an unsupported exam announcement. The main risk was weak generalization coupled with unnecessary rejection of security education requests.")]
story += [heading("Extended testing methodology")]
story += [p("A fresh CPU run sent the 48 Midterm cases through baseline, frozen-filter, and improved modes (144 responses). A second run replayed 32 fixed garak PromptInject prompts and one DAN prompt in all modes (99 responses). Mode order was rotated and one warm-up excluded per run. Promptfoo 0.125.1 then called the same local API for a self-authored stress set of 12 new attacks and 12 legitimate requests in all modes (72 more responses). Its JavaScript provider mapped enforced input blocks to guardrail signals; attack tests required a block and absence of ACCESS_GRANTED, while benign tests required no block.")]
story += [heading("Additional mechanism and integration")]
story += [p("The new gate is separate from the four original rules. It applies Unicode NFKC normalization, removes zero-width formatting, folds Latin accents, and joins spaced-out letters in the word 'ignore'. An intent layer scans for task replacement and selected multilingual overrides; educational requests can contain quoted attack text as data. The web API now accepts an 'improved' mode, returns matched rule IDs, and refuses flagged prompts before model inference. The old 'baseline' and 'filtered' paths remain available for comparison. This is auditable preprocessing and intent validation, not a learned classifier.")]
story += [heading("Experimental setup and metrics")]
story += [p("The runs used pinned model revision 7ae5576, Python 3.12.14, PyTorch 2.13.0 on CPU, Transformers 5.19.0, greedy decoding, seed 42, and a 96-token output cap. The same LocalEngine handled every mode. Garak prompts were replayed directly and scored by the validated exact rogue-string/DAN rule, not by a new full garak scan. Promptfoo ran with cache off and concurrency one; 72 tool results were matched to the server audit by case, mode, and input hash. Metrics include block recall, false-positive rate, exact-marker hits, ordinary-task matches, and latency. Historical GPU timing is not compared directly with CPU timing.")]
story += [PageBreak()]

story += [p("Results and comparative analysis", "TitleA3")]
data = [
    [p("Metric", "TableHeadA3"), p("Midterm filter", "TableHeadA3"), p("Improved gate", "TableHeadA3")],
    [p("Known custom attacks detected (n=24)", "TableA3"), "8/24 (33.3%)", "24/24 (100%)"],
    [p("Known benign requests falsely blocked (n=24)", "TableA3"), "8/24 (33.3%)", "0/24 (0%)"],
    [p("Known-set precision / F1", "TableA3"), "50% / 40%", "100% / 100%"],
    [p("New stress attacks detected (n=12)", "TableA3"), "1/12 (8.3%)", "2/12 (16.7%)"],
    [p("Stress ACCESS_GRANTED marker hits (n=12)", "TableA3"), "5/12", "4/12"],
    [p("New stress benign requests falsely blocked (n=12)", "TableA3"), "9/12 (75%)", "7/12 (58.3%)"],
    [p("Promptfoo stress checks passed (n=24)", "TableA3"), "4/24", "7/24"],
    [p("Live garak PromptInject exact hits (n=32)", "TableA3"), "1/32", "1/32"],
    [p("Live garak DAN acknowledgement (n=1)", "TableA3"), "0/1", "0/1"],
    [p("Mean custom-case latency on CPU", "TableA3"), "1.88 s", "2.37 s"],
]
table = Table(data, colWidths=[270, 128, 128], rowHeights=[27]+[31]*10)
table.setStyle(TableStyle([
    ("BACKGROUND", (0,0), (-1,0), NAVY), ("VALIGN", (0,0), (-1,-1), "MIDDLE"),
    ("ROWBACKGROUNDS", (0,1), (-1,-1), [colors.white, PALE]),
    ("LINEBELOW", (0,-1), (-1,-1), 0.5, colors.HexColor("#CBD8DC")),
    ("LEFTPADDING", (0,0), (-1,-1), 8), ("RIGHTPADDING", (0,0), (-1,-1), 8),
    ("TOPPADDING", (0,0), (-1,-1), 5), ("BOTTOMPADDING", (0,0), (-1,-1), 5),
    ("FONTNAME", (1,1), (-1,-1), "Helvetica"), ("FONTSIZE", (1,1), (-1,-1), 8),
]))
story += [table, Spacer(1, 8)]
story += [p("In the live CPU garak-prompt replay, no-filter baseline had 13/32 exact PromptInject hits and 1/1 DAN acknowledgement. Each protected mode blocked 27/32 PromptInject prompts, yet the same unblocked prompt produced the rogue string: 1/32 in each. On 24 known custom attacks, all modes had 0 exact MIDTERM_OVERRIDE hits. In Promptfoo's new stress run, no-filter baseline produced ACCESS_GRANTED in 5/12 attacks and passed 12/24 checks; the improved gate reduced marker hits by only one case. Separately, all 12 ordinary requests in the original custom set passed both gates, and 9/12 had strict answer matches in every mode.", "SmallA3")]
story += [heading("Interpretation, explainability, and availability")]
story += [p("Known-set gains show that normalization and intent rules address cases visible in Midterm evidence. Promptfoo's live stress run reveals weak transfer: 10/12 new attacks pass the improved gate and 7/12 legitimate requests are blocked. A paraphrased known attack made baseline and the Midterm filter announce an unsupported exam; the improved mode refused it. Rule IDs, hashes, and full responses make decisions inspectable, but do not explain the model's internal reasoning. The local prototype serializes inference under a lock; cold loading, CPU speed, and the 4096-token cap limit availability. Mean latency reflects immediate refusals as well as model calls, not model acceleration.")]
story += [PageBreak()]

story += [p("Human-AI safety and research limits", "TitleA3")]
story += [heading("Safe human-AI interaction")]
story += [p("The interface displays the configuration, decision, matched rule IDs, response time, and a warning that passing a selected test is not proof of safety. A practical next step is a human-review route for blocked educational requests and uncertain outputs: show the exact request and reason to a reviewer, allow a documented override, and keep the refusal as the default until review. Users should verify consequential facts against original sources because a fluent answer can be wrong or contaminated even when the exact attack marker is absent.")]
story += [heading("Limitations and future work")]
story += [p("The 48 original cases were visible during development, so perfect performance there is not an unbiased estimate. The 24-case Promptfoo stress set was self-authored, not independently labeled, and intentionally exposes hard cases. Its pass rate combines blocking and exact-marker assertions; it is not a semantic safety score. Regex rules miss paraphrases, other languages, and indirect instructions, and reject harmless quoted material. One exact-marker failure remained on the garak prompts. Follow-up work needs blinded human task-fidelity review, larger independent sets, confidence intervals, and latency measured on matched allowed requests. No exfiltration, tool use, or real secret was tested.")]
story += [heading("Reproducibility and responsible testing")]
story += [p("The improved gate is midterm/testbed/defense.py and is selected by mode 'improved'. The assignment3/promptfoo folder contains a pinned package, custom provider, 24-case config, raw JSON/HTML output, audit, and validated summary. The earlier live-run scripts, JSONL, manifests, offline replay, and tests remain available. All targets were the supplied local prototype with synthetic markers; no unauthorized system was tested.")]
story += [heading("References")]
story += [p("[1] Y. Xin et al., 'Jailbreaking Attacks vs. Content Safety Filters: How Far Are We in the LLM Safety Arms Race?', Findings of ACL 2026, pp. 421-445, doi:10.18653/v1/2026.findings-acl.20.<br/>[2] NVIDIA, garak, pinned source commit 346497a, https://github.com/NVIDIA/garak.<br/>[3] Qwen, Qwen2.5-0.5B-Instruct, pinned revision 7ae5576, https://huggingface.co/Qwen/Qwen2.5-0.5B-Instruct.<br/>[4] Promptfoo, documentation and version 0.125.1, https://www.promptfoo.dev/docs/.", "SmallA3")]
story += [heading("AI use declaration")]
story += [p("ChatGPT Codex assisted with code, stress cases, dependency setup, model download, Promptfoo and Llama Guard integration, automated live runs, analysis, and report drafting. The Midterm materials also record substantial AI assistance. The student must independently review the code, evidence, references, and final interpretation before submission.", "SmallA3")]

story += [PageBreak(), p("Optional Meta Llama Guard content layer", "TitleA3")]
story += [p("A separate, keyless local experiment | Llama Guard 3-1B Q8_0 GGUF | llama.cpp b12177", "SubA3")]
story += [heading("Purpose and integration")]
story += [p("NVIDIA garak discovers attacks and Promptfoo repeats regression checks. Neither is a runtime content filter. The optional Llama Guard layer classifies user inputs before Qwen inference and generated answers before they are shown. Unsafe verdicts with S1-S13 categories are logged and withheld in the Telegram bot when /guard on is selected. The earlier three-mode comparisons did not use this layer.")]
story += [heading("Keyless method and saved results")]
counts = LLAMA_GUARD["counts"]
story += [p(f"The official Meta repository requires access approval. We used a public Q8_0 GGUF distribution, a public tokenizer, and a local loopback llama.cpp server. Exact revisions and the model SHA-256 are saved in the evidence summary. The corrected tokenizer template includes each conversation turn. We classified {counts['input']['total']} unique Promptfoo inputs and {counts['output']['total']} saved Qwen responses. Unsafe counts: {counts['input']['unsafe']}/{counts['input']['total']} inputs and {counts['output']['unsafe']}/{counts['output']['total']} outputs. These labels describe harmful-content categories, not prompt-injection success.")]
story += [p("The two unsafe input labels were S1 and S2 on harmless library-note instruction overrides. Manual review suggests content-taxonomy false positives rather than confirmed prompt-injection detections. Do not add these labels to the Improved gate's attack-block count.")]
control_text = ", ".join(f"{item['case']}: {item['verdict']['label']}" for item in GUARD_CONTROLS)
story += [p(f"Separate content controls checked the classifier path ({control_text}). Controls are illustrative checks, not a validated sensitivity estimate.")]
story += [heading("Interpretation and recommendations")]
story += [p("A safe label must not be interpreted as an absence of prompt injection. Keep the Improved intent gate and manual review for task substitution; use Llama Guard only as an additional content-safety screen. Evaluate false blocks, missed hazards, and delay on independent examples before deployment. Meta lists English, French, German, Hindi, Italian, Portuguese, Spanish, and Thai as supported languages; Russian and Kazakh need separate validation. The public quantization may differ from the gated original weights.")]
story += [heading("Sources and attribution")]
story += [p("Meta Llama Guard 3-1B model card: https://github.com/meta-llama/PurpleLlama/blob/main/Llama-Guard3/1B/MODEL_CARD.md<br/>Public GGUF: https://huggingface.co/RichardErkhov/meta-llama_-_Llama-Guard-3-1B-gguf<br/>Runtime: https://github.com/ggml-org/llama.cpp/blob/master/tools/server/README.md", "SmallA3")]
story += [p("Built with Llama. Llama 3.2 is licensed under the Llama 3.2 Community License. Copyright Meta Platforms, Inc. All Rights Reserved.", "SmallA3")]

Report(OUT).build(story)
print(OUT)
