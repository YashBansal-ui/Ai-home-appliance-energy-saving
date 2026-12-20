"""Tariff (the only setting). Saved in settings.json so it survives a restart."""
import json
from .config import DEFAULT_SETTINGS, SETTINGS_FILE


def load() -> dict:
    cfg = dict(DEFAULT_SETTINGS)
    try:
        cfg.update(json.loads(SETTINGS_FILE.read_text()))
    except (FileNotFoundError, ValueError):
        pass
    return cfg


def save(cfg: dict) -> None:
    SETTINGS_FILE.write_text(json.dumps(cfg, indent=2))


def tariff() -> float:
    return float(load()["tariff"])
