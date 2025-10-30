import json
import os


DEFAULT_CONFIG = {
    'data_file': 'data/students.json',
    'storage_format': 'json',  # 'json' or 'xml'
    'log_level': 'INFO'
}


def load_config(path: str = 'config/config.json') -> dict:
    if not os.path.exists(path):
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, 'w', encoding='utf-8') as f:
            json.dump(DEFAULT_CONFIG, f, indent=2)
        return dict(DEFAULT_CONFIG)
    try:
        with open(path, 'r', encoding='utf-8') as f:
            data = json.load(f)
            merged = dict(DEFAULT_CONFIG)
            merged.update(data or {})
            return merged
    except Exception:
        return dict(DEFAULT_CONFIG)


