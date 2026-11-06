# AI use declaration

ChatGPT Codex substantially assisted with the Assignment 3 extension. It wrote
the new gate, integrated the third mode, authored the stress cases and replay
scripts, integrated Promptfoo as a second listed evaluation tool, integrated
optional Meta Llama Guard content moderation through llama.cpp, installed
dependencies and downloaded the public models, ran the live and automated
analyses and unit tests, and drafted the report.

The historical Midterm responses and garak outputs predate this work. Assignment
3 also contains a fresh CPU run of 48 custom cases in three modes, a direct
live replay of 33 garak prompts in three modes, and 72 live Promptfoo calls for
24 new stress cases in three modes. The stress cases also have a separate
gate-only offline check. The student should independently inspect the source
code, verify labels and interpretation against raw outputs, and approve the
final report before submission. The direct garak prompt replay was not a new
official garak scan. The Promptfoo assertions measure selected blocking and
exact-marker outcomes, not comprehensive semantic safety.
