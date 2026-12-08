import json, os, urllib.request
class TelegramNotifier:
    def __init__(self, token=None, chat_id=None): self.token=token or os.getenv("TELEGRAM_BOT_TOKEN"); self.chat_id=chat_id or os.getenv("TELEGRAM_CHAT_ID")
    def send(self, message):
        if not self.token or not self.chat_id: return False
        data=json.dumps({"chat_id":self.chat_id,"text":message}).encode()
        request=urllib.request.Request(f"https://api.telegram.org/bot{self.token}/sendMessage", data=data, headers={"Content-Type":"application/json"})
        try:
            with urllib.request.urlopen(request, timeout=10): return True
        except OSError: return False
