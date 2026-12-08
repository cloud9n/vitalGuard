from collections import defaultdict, deque
from datetime import datetime, timedelta, timezone

class ThreatDetector:
    def __init__(self, config, incidents):
        self.config, self.incidents = config, incidents
        self.failures = defaultdict(deque)
        self.recent = {}

    def process(self, event):
        category = event.get("category")
        if category == "ssh_auth_failure":
            ip = event.get("source_ip", "unknown"); now = datetime.now(timezone.utc)
            q = self.failures[ip]; q.append(now)
            cutoff = now - timedelta(seconds=self.config["detection"]["brute_force_window_seconds"])
            while q and q[0] < cutoff: q.popleft()
            if len(q) >= self.config["detection"]["brute_force_threshold"]:
                return self._emit("ssh_brute_force", "high", f"Repeated SSH failures from {ip}", event, ip)
        if category == "ssh_root_attempt":
            return self._emit("root_login_attempt", "high", "SSH authentication targeted root", event, event.get("source_ip"))
        if category == "file_changed":
            return self._emit("file_tampering", "high", f"Critical file changed: {event.get('path')}", event)
        if category == "privileged_group_change":
            return self._emit("privileged_group_change", "critical", "Privileged group membership changed", event)
        if category == "service_down":
            return self._emit("security_service_failure", "high", f"Critical service is down: {event.get('service')}", event)
        return None

    def _emit(self, category, severity, description, evidence, source_ip=None):
        key = f"{category}:{source_ip or evidence.get('path') or evidence.get('service') or ''}"
        now = datetime.now(timezone.utc)
        if key in self.recent and (now - self.recent[key]).total_seconds() < self.config["detection"]["incident_dedup_seconds"]:
            return None
        self.recent[key] = now
        return self.incidents.record(category, severity, description, evidence, source_ip)
