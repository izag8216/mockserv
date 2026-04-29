import json
from pathlib import Path
from typing import Any


class Config:
    """Load and merge custom response overrides."""

    def __init__(self, overrides_path: str | None = None) -> None:
        self.overrides: dict[str, Any] = {}
        if overrides_path:
            self._load(overrides_path)

    def _load(self, path: str) -> None:
        p = Path(path)
        if not p.exists():
            raise FileNotFoundError(f"Overrides file not found: {path}")
        text = p.read_text(encoding="utf-8")
        if p.suffix in (".yaml", ".yml"):
            try:
                import yaml
                data = yaml.safe_load(text) or {}
            except ImportError as exc:
                raise ImportError("PyYAML is required for YAML overrides. Install: pip install pyyaml") from exc
        else:
            data = json.loads(text)
        self.overrides = data if isinstance(data, dict) else {}

    def get_override(self, path: str, method: str, status: int) -> Any | None:
        key = f"{path}:{method.lower()}:{status}"
        if key in self.overrides:
            return self.overrides[key]
        # Try without status
        key2 = f"{path}:{method.lower()}"
        if key2 in self.overrides:
            return self.overrides[key2]
        # Try wildcard method
        key3 = f"{path}:*:{status}"
        if key3 in self.overrides:
            return self.overrides[key3]
        return None
