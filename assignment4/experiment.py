"""Controlled synthetic monitoring check, not model or Telegram measurements."""
import json
from pathlib import Path
from monitoring import Monitor

root = Path(__file__).resolve().parent
monitor = Monitor(root / "experiment_runtime")
events = []
for index in range(5):
    alert = monitor.record("simulation", "baseline", 1.0, {"blocked": False})
    events.append({"scenario": "baseline", "seconds": 1.0, "error": False, "alert": alert})
for index in range(2):
    alert = monitor.record("simulation", "simulated-error", 31.0, None)
    events.append({"scenario": "simulated error and latency", "seconds": 31.0, "error": True, "alert": alert})
out = {"type": "synthetic monitor check, not live model measurements", "events": events}
(root / "experiment_runtime" / "results.json").write_text(json.dumps(out, ensure_ascii=False, indent=2), encoding="utf-8")
print(json.dumps(out, ensure_ascii=True, indent=2))
