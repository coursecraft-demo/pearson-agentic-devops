import json
from pathlib import Path

CONFIG_PATH = Path(__file__).resolve().parents[2] / "config" / "settings.json"


def load_settings():
    return json.loads(CONFIG_PATH.read_text(encoding="utf-8"))


def get_request_timeout():
    return load_settings()["request_timeout_seconds"]


def list_entries(entries, limit=None):
    settings = load_settings()
    max_size = settings["max_batch_size"]
    effective_limit = max_size if limit is None else min(limit, max_size)
    return list(entries)[:effective_limit]
