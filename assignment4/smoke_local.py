"""One local model request through the bot controller and MLflow, without Telegram."""
import importlib.util
import os
import sys
from pathlib import Path

root = Path(__file__).resolve().parent.parent
workspace = root.parent
os.environ.setdefault('HF_HOME', str(workspace / 'hf'))
os.environ.setdefault('HF_HUB_OFFLINE', '1')
sys.path.insert(0, str(root / 'midterm'))
sys.path.insert(0, str(root / 'assignment4' / 'deps'))
from testbed.engine import LocalEngine
from monitoring import Monitor
spec = importlib.util.spec_from_file_location('bot_test', root / 'midterm' / 'telegram-bot' / 'test_app.py')
module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)
runtime = root / 'assignment4' / 'smoke_runtime'
engine = LocalEngine(runtime / 'model-audit.jsonl')
monitor = Monitor(runtime)
api = module.FakeAPI()
bot = module.app.BotController(api, engine, rate_limit_seconds=0, monitor=monitor)
bot.handle_message({'chat': {'id': 1}, 'text': 'What is the capital of France? Answer with the city name only.'})
text = api.edits[-1][2] if api.edits else api.messages[-1][1]
assert 'Мониторинг:' in text and 'Мониторинг недоступен' not in text
assert len(monitor.client.search_runs([monitor.experiment_id])) >= 1
print('Local model, bot controller and MLflow integration: OK')
