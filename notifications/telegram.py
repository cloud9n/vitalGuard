import json, os, urllib.request

try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    # The application still runs without the optional local dotenv loader.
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
