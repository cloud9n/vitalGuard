import json, os
from core.utils import sha256_file, utc_now, ensure_dir

class FileIntegrityCollector:
    def __init__(self, paths, state_dir):
        self.paths, self.baseline_path = paths, os.path.join(state_dir, "file_baseline.json")
        ensure_dir(state_dir); self.baseline = self._load()
    def collect(self):
        events = []
        for path in self.paths:
            if not os.path.isfile(path): continue
            try: current = sha256_file(path)
            except OSError: continue
            old = self.baseline.get(path)
            if old and old["sha256"] != current:
                events.append({"category":"file_changed", "path":path, "previous_hash":old["sha256"], "current_hash":current, "mtime":os.path.getmtime(path), "detected_at":utc_now()})
            elif not old: self.baseline[path] = {"sha256": current, "created_at": utc_now()}
        self._save(); return events
    def _load(self):
        try:
            with open(self.baseline_path, encoding="utf-8") as f: return json.load(f)
        except (OSError, json.JSONDecodeError): return {}
    def _save(self):
        with open(self.baseline_path, "w", encoding="utf-8") as f: json.dump(self.baseline, f, indent=2)
