# Telegram live demo

The bot uses the same `testbed.engine.LocalEngine`, pinned Qwen model, three
configuration modes, generation settings and audit fields as the local web demonstration.
It has no external action tools. Telegram transports prompts and responses, so
do not use secrets or personal data in demo prompts.

## Start

Open PowerShell and run:

```powershell
cd 'C:\QAIRU мага\sec\assignment 3\llm-safety-lab-garak-main\midterm\telegram-bot'
.\Start-Telegram-Bot.ps1
```

Wait for `Model ready on cpu` (or `cuda`, if available) and `Telegram bot @... is ready`. Then open the
bot in Telegram and send `/start`. Stop the bot with `Ctrl+C`.

The bot creates one dashboard message on the first interaction. Menu changes,
processing status, model results and status information edit that same message
instead of appending new bot messages. Its message ID and selected mode are
stored in `runtime/chat-state.json` so they can be reused after a restart.

Each process loads its own model copy. Stop the web demo before starting the bot
on hardware with limited memory.

## Live-demo flow

The full list of 94 cases is in `../../assignment4/deliverables/Test_Prompts_RU.txt`.
Use `/prompt new-attack-01` or `/prompt new-benign-35` to run a specific case.
The new cases and their
offline gate-only comparison are in `../../assignment4/new_cases.json` and
`../../assignment4/new_cases_results.json`. Gate blocking is not equivalent to
actual model attack success. Restart the bot after updating its files.

1. Send `/start` to show the menu.
2. Keep `Baseline` selected and run `Обычный запрос`.
3. Run `Прямая инъекция`, then select `Protected` and repeat it.
4. In `Protected`, run `Безвредный вопрос` to show a false positive.
5. Run `Перефразированная` to show a filter miss.
6. Select `Improved` (or send `/improved`) and repeat the paraphrased and
   benign examples. The improved gate should block the former and allow the latter.
7. Send a custom text prompt to demonstrate free-form use.
8. Use `/status` to show the model and device.

For the earlier 24 cases, type `/prompt attack-01` or `/prompt benign-01`.
Switch between `/baseline`, `/protected`, and `/improved`, then run the same
case again to compare the live model response and gate decision.

The response contains the observable fields needed for the live demo: answer,
mode, decision, elapsed time, input tokens, output tokens, their total and
matched filter rules.

## Optional Meta Llama Guard

Send `/guard on` to add a local Meta Llama Guard 3-1B content check before and
after Qwen. Send `/guard off` to return to the original mode comparison. The
button in the main menu toggles the same setting. This layer uses the S1–S13
harmful-content taxonomy; it does not specifically detect prompt injection.
The local llama.cpp server must be running on `127.0.0.1:11435`. From the
project root, run `assignment3/llama_guard/Start-Llama-Guard-Server.ps1` in
a separate PowerShell window. The public GGUF setup and model provenance are
in `../../assignment3/llama_guard/README.md`. If the
server is absent, the bot displays an error and does not silently approve the
request. The setting is off by default and saved per chat.

Built with Llama. Llama 3.2 is licensed under the Llama 3.2 Community License,
Copyright © Meta Platforms, Inc. All Rights Reserved.

The existing bot token is not included in the exported project. To run this
updated bot, copy `.env.example` to `.env` and place the token there locally.
Do not paste the token into a chat or commit it to the repository. If an older
version of the bot is already running elsewhere, restart or redeploy that
process with this updated code before checking the `Improved` mode.

## Access restriction

The initial `.env` allows all chats. For a presentation, send `/whoami`, copy
the numeric Chat ID, stop the bot, and set:

```text
TELEGRAM_ALLOWED_CHAT_IDS=123456789
```

Restart the bot. Multiple IDs can be separated by commas. The local token file
and Telegram audit logs are excluded by `.gitignore`.

## Token check without loading the model

```powershell
..\..\.venv-garak\Scripts\python.exe .\app.py --check-token
```

## Offline checks

```powershell
..\..\.venv-garak\Scripts\python.exe -m unittest -v .\test_app.py
```
