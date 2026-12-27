import json
from pathlib import Path


def load_settings():
    settings_path = Path(__file__).resolve().parents[2] / "config" / "settings.json"
    return json.loads(settings_path.read_text(encoding="utf-8"))
