from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CONFIG_PATH = ROOT / "config.json"
DATA_DIR = ROOT / "data"
DATA_DIR.mkdir(exist_ok=True)


def load_config() -> dict:
    if not CONFIG_PATH.exists():
        return {}
    return json.loads(CONFIG_PATH.read_text(encoding="utf-8"))


def save_config(data: dict) -> None:
    CONFIG_PATH.write_text(json.dumps(data, indent=2), encoding="utf-8")


def update_config(key: str, value) -> None:
    cfg = load_config()
    cfg[key] = value
    save_config(cfg)


class AccountStore:
    def __init__(self, account_num: int):
        self.dir = DATA_DIR / f"acc_{account_num}"
        self.dir.mkdir(parents=True, exist_ok=True)

    def _path(self, name: str) -> Path:
        return self.dir / f"{name}.json"

    def load(self, name: str, default=None):
        p = self._path(name)
        if not p.exists():
            return {} if default is None else default
        try:
            return json.loads(p.read_text(encoding="utf-8"))
        except Exception:
            return {} if default is None else default

    def save(self, name: str, data) -> None:
        self._path(name).write_text(json.dumps(data, indent=2), encoding="utf-8")