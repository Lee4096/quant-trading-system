# tools/data_utils.py
import os
import json
import hashlib
from datetime import datetime, timedelta
from config.settings import CACHE_DIR


def cache_key(func_name: str, **kwargs) -> str:
    raw = f"{func_name}_{json.dumps(kwargs, sort_keys=True)}"
    return hashlib.md5(raw.encode()).hexdigest()


def save_cache(key: str, data: dict):
    path = os.path.join(CACHE_DIR, f"{key}.json")
    with open(path, "w") as f:
        json.dump(data, f, indent=2)


def load_cache(key: str, max_age_hours: int = 24) -> dict | None:
    path = os.path.join(CACHE_DIR, f"{key}.json")
    if not os.path.exists(path):
        return None
    mtime = datetime.fromtimestamp(os.path.getmtime(path))
    if datetime.now() - mtime > timedelta(hours=max_age_hours):
        return None
    with open(path, "r") as f:
        return json.load(f)
