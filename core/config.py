import os
from pathlib import Path

try:
    import yaml
except ImportError:  # Configuration remains importable for diagnostics.
    yaml = None

DEFAULTS = {
    "app": {"state_dir": "./state", "log_file": "./logs/vitalguard.jsonl", "approval_mode": True},
    "monitoring": {"critical_files": [], "allowed_ports": [], "critical_services": []},
    "detection": {"brute_force_threshold": 5, "brute_force_window_seconds": 300, "incident_dedup_seconds": 900},
    "response": {"block_duration_seconds": 3600, "allowlist": ["127.0.0.1", "::1"]},
}

def _merge(base, extra):
    for key, value in extra.items():
        if isinstance(value, dict) and isinstance(base.get(key), dict):
            _merge(base[key], value)
        else:
            base[key] = value
    return base

def load_config(path="config/config.yaml"):
    if yaml is None:
        raise RuntimeError("PyYAML is required to load configuration")
    with open(path, encoding="utf-8") as stream:
        data = yaml.safe_load(stream) or {}
    config = _merge({k: (v.copy() if isinstance(v, dict) else v) for k, v in DEFAULTS.items()}, data)
    rules_path = os.path.join(os.path.dirname(path), "response_policies.yaml")
    if os.path.exists(rules_path):
        with open(rules_path, encoding="utf-8") as stream:
            config["response_policies"] = (yaml.safe_load(stream) or {}).get("policies", {})
    root = str(Path(path).resolve().parent.parent)
    for key in ("state_dir", "log_file"):
        value = config["app"].get(key)
        if value and not os.path.isabs(value):
            config["app"][key] = os.path.join(root, value)
    return config
