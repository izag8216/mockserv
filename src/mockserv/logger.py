import json
from datetime import datetime, timezone
from pathlib import Path


class RequestLogger:
    """Log incoming requests to stdout and/or file."""

    def __init__(self, enabled: bool = False, log_file: str | None = None) -> None:
        self.enabled = enabled
        self.log_file = Path(log_file) if log_file else None
        if self.log_file:
            self.log_file.parent.mkdir(parents=True, exist_ok=True)

    def log(self, method: str, path: str, status: int, duration_ms: float) -> None:
        if not self.enabled and not self.log_file:
            return
        entry = {
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "method": method,
            "path": path,
            "status": status,
            "duration_ms": round(duration_ms, 3),
        }
        if self.enabled:
            print(f"{entry['timestamp']} {method} {path} -> {status} ({duration_ms:.1f}ms)")
        if self.log_file:
            with self.log_file.open("a", encoding="utf-8") as f:
                f.write(json.dumps(entry, ensure_ascii=False) + "\n")
