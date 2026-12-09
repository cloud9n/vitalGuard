import unittest
from unittest.mock import patch

from notifications.telegram import TelegramNotifier


class NotificationTests(unittest.TestCase):
    @patch("notifications.telegram.urllib.request.urlopen")
    def test_shutdown_alert_contains_host_and_reason(self, urlopen):
        notifier = TelegramNotifier(token="token", chat_id="123")

        self.assertTrue(notifier.send_shutdown("test-host", "Received SIGTERM"))
        payload = urlopen.call_args.args[0].data.decode("utf-8")
        self.assertIn("VitalGuard shutdown detected", payload)
        self.assertIn("test-host", payload)
        self.assertIn("Received SIGTERM", payload)


if __name__ == "__main__":
    unittest.main()
