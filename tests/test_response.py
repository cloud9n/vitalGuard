import tempfile, unittest
from core.incident_manager import IncidentManager
from core.response_engine import ResponseEngine

class FakeFirewall:
    def block_ip(self, ip, duration): return "blocked"

class ResponseTests(unittest.TestCase):
    def test_approval_required_by_default(self):
        with tempfile.TemporaryDirectory() as d:
            cfg={"app":{"approval_mode":True},"response":{"block_duration_seconds":60}}
            mgr=IncidentManager(d,d+"/events.jsonl"); engine=ResponseEngine(cfg,mgr,firewall=FakeFirewall())
            incident={"incident_id":"VG-TEST","category":"ssh_brute_force","source_ip":"8.8.8.8","evidence":{}}
            self.assertEqual(engine.handle(incident)["approval_status"],"pending")
            self.assertEqual(engine.handle(incident,approved=True)["result"],"blocked")

if __name__ == "__main__": unittest.main()
