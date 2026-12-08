import json
import os
import socket
import threading
from .utils import ensure_dir, incident_id, utc_now

class IncidentManager:
    def __init__(self, state_dir, log_file):
        self.state_dir, self.log_file = state_dir, log_file
        self.incident_file = os.path.join(state_dir, "incidents.jsonl")
        self._lock = threading.Lock()
        ensure_dir(state_dir); ensure_dir(os.path.dirname(log_file) or ".")

    def record(self, category, severity, description, evidence=None, source_ip=None, host=None):
        item = {"incident_id": incident_id(), "timestamp": utc_now(), "host": host or socket.gethostname(),
                "category": category, "severity": severity, "description": description,
                "source_ip": source_ip, "evidence": evidence or {}, "recommended_response": "Review and approve response",
                "status": "open"}
        self._append(self.incident_file, item); self._append(self.log_file, {"type": "incident", **item})
        return item

    def action(self, incident, action, result, approved=False, error=None):
        item = {"type": "response_action", "incident_id": incident["incident_id"], "action": action,
                "timestamp": utc_now(), "result": result, "approval_status": "approved" if approved else "pending", "error": error}
        self._append(self.log_file, item); return item

    def list_incidents(self):
        if not os.path.exists(self.incident_file): return []
        with open(self.incident_file, encoding="utf-8") as stream:
            return [json.loads(line) for line in stream if line.strip()]

    def _append(self, path, item):
        with self._lock:
            with open(path, "a", encoding="utf-8") as stream:
                stream.write(json.dumps(item, sort_keys=True, default=str) + "\n")
