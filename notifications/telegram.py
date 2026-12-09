import json, os, urllib.request
from datetime import datetime, timezone
from pathlib import Path

try:
    from dotenv import load_dotenv
    load_dotenv(dotenv_path=Path(__file__).resolve().parents[1] / ".env")
except ImportError:
    # Keep local development working even before dependencies are installed.
    dotenv_path = Path(__file__).resolve().parents[1] / ".env"
    try:
        for line in dotenv_path.read_text(encoding="utf-8").splitlines():
            line = line.strip()
            if not line or line.startswith("#") or "=" not in line:
                continue
            key, value = line.split("=", 1)
            os.environ.setdefault(key.strip(), value.strip().strip("\"'"))
    except OSError:
        pass

class TelegramNotifier:
    def __init__(self, token=None, chat_id=None):
        self.token = token or os.getenv("TELEGRAM_BOT_TOKEN")
        self.chat_id = chat_id or os.getenv("TELEGRAM_CHAT_ID")

    @property
    def configured(self):
        return bool(self.token and self.chat_id)

    def send(self, message):
        if not self.configured:
            return False
        data = json.dumps({"chat_id": self.chat_id, "text": message}).encode()
        request = urllib.request.Request(
            f"https://api.telegram.org/bot{self.token}/sendMessage",
            data=data,
            headers={"Content-Type":"application/json"},
        )
        try:
            with urllib.request.urlopen(request, timeout=10):
                return True
        except OSError:
            return False

    def send_status(self, hostname, incidents, approval_mode):
        report = incidents.list_incidents()
        open_count = sum(1 for item in report if item.get("status") == "open")
        high_count = sum(1 for item in report if item.get("severity") in ("high", "critical"))
        message = (
            "🛡️ VitalGuard status report\n\n"
            f"Host: {hostname}\n"
            f"Status: MONITORING ACTIVE\n"
            f"Incidents recorded: {len(report)}\n"
            f"Open incidents: {open_count}\n"
            f"High/Critical incidents: {high_count}\n"
            f"Approval mode: {'ON' if approval_mode else 'OFF'}"
        )
        return self.send(message)

    def send_shutdown(self, hostname, reason):
        """Notify the administrator that the process received a shutdown request."""
        message = (
            "⚠️ VitalGuard shutdown detected\n\n"
            f"Host: {hostname}\n"
            "Status: STOPPING\n"
            f"Reason: {reason}\n"
            f"Detected: {datetime.now(timezone.utc).isoformat()}"
        )
        return self.send(message)

    def get_updates(self, offset=None):
        """Read pending bot commands using Telegram long polling."""
        if not self.configured:
            return []
        query = "?timeout=1"
        if offset is not None:
            query += f"&offset={int(offset)}"
        request = urllib.request.Request(f"https://api.telegram.org/bot{self.token}/getUpdates{query}")
        try:
            with urllib.request.urlopen(request, timeout=5) as response:
                payload = json.load(response)
            return payload.get("result", []) if payload.get("ok") else []
        except (OSError, ValueError):
            return []

    def send_health(self, health):
        uptime = f"{health['uptime_hours']} hours" if health["uptime_hours"] is not None else "unavailable"
        message = (
            "🩺 VitalGuard server health\n\n"
            f"Status: {health['status']}\n"
            f"Host: {health['hostname']}\n"
            f"Platform: {health['platform']}\n"
            f"Python: {health['python']}\n"
            f"Disk free: {health['disk_free_gb']} GB ({health['disk_free_percent']}%)\n"
            f"Uptime: {uptime}\n"
            f"Checked: {health['checked_at']}"
        )
        return self.send(message)

    def send_report(self, incidents):
        records = incidents.list_incidents()
        by_severity = {}
        for item in records:
            severity = item.get("severity", "unknown")
            by_severity[severity] = by_severity.get(severity, 0) + 1
        severity_text = ", ".join(f"{key}: {value}" for key, value in sorted(by_severity.items())) or "none"
        recent = records[-5:]
        recent_text = "\n".join(
            f"• {item.get('incident_id')} — {item.get('severity')} — {item.get('category')}"
            for item in recent
        ) or "No incidents recorded."
        message = (
            "📊 VitalGuard security report\n\n"
            f"Total incidents: {len(records)}\n"
            f"By severity: {severity_text}\n\n"
            f"Latest incidents:\n{recent_text}"
        )
        return self.send(message)
