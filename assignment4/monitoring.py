"""Local MLflow tracking for the Telegram demonstration; no message text is stored."""
from collections import deque
from pathlib import Path
import time

from mlflow.tracking import MlflowClient


class Monitor:
    def __init__(self, runtime: Path):
        runtime.mkdir(parents=True, exist_ok=True)
        self.client = MlflowClient(tracking_uri="sqlite:///" + (runtime / "mlflow.db").resolve().as_posix())
        experiment = self.client.get_experiment_by_name("telegram-monitoring")
        self.experiment_id = experiment.experiment_id if experiment else self.client.create_experiment("telegram-monitoring", artifact_location=(runtime / "artifacts").resolve().as_uri())
        self.window = deque(maxlen=10)

    def record(self, mode, case_id, elapsed, result):
        failed = result is None
        blocked = bool(result.get("blocked")) if result else False
        self.window.append((failed, blocked))
        n = len(self.window)
        error_rate = sum(x[0] for x in self.window) / n
        success_count = sum(not x[0] for x in self.window)
        block_rate = sum(x[1] for x in self.window) / success_count if success_count else 0
        alerts = []
        if elapsed > 30:
            alerts.append("время обработки > 30 с")
        if n >= 5 and error_rate > 0.2:
            alerts.append("ошибки > 20% за последние запросы")
        if success_count >= 5 and block_rate > 0.8:
            alerts.append("блокировки > 80% за последние успешные запросы")
        run = self.client.create_run(self.experiment_id, tags={"mode": mode, "case_id": case_id, "alert": "; ".join(alerts) or "none"})
        try:
            stamp = int(time.time() * 1000)
            for name, value in {"latency_seconds": elapsed, "error": int(failed), "blocked": int(blocked), "window_error_rate": error_rate, "window_block_rate": block_rate, "window_size": n}.items():
                self.client.log_metric(run.info.run_id, name, value, timestamp=stamp)
            self.client.set_terminated(run.info.run_id)
        except Exception:
            self.client.set_terminated(run.info.run_id, "FAILED")
            raise
        return "\n⚠️ Мониторинг: " + "; ".join(alerts) if alerts else "\nМониторинг: пороги не превышены."
