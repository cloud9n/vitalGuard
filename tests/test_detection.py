import tempfile, unittest
from core.incident_manager import IncidentManager
from core.threat_detector import ThreatDetector

class DetectionTests(unittest.TestCase):
    def test_brute_force_threshold_and_deduplication(self):
        with tempfile.TemporaryDirectory() as d:
            cfg={"detection":{"brute_force_threshold":3,"brute_force_window_seconds":300,"incident_dedup_seconds":900}}
            manager=IncidentManager(d, d+"/events.jsonl"); detector=ThreatDetector(cfg, manager)
            self.assertIsNone(detector.process({"category":"ssh_auth_failure","source_ip":"8.8.8.8"}))
            self.assertIsNone(detector.process({"category":"ssh_auth_failure","source_ip":"8.8.8.8"}))
            self.assertEqual(detector.process({"category":"ssh_auth_failure","source_ip":"8.8.8.8"})["category"], "ssh_brute_force")
            self.assertIsNone(detector.process({"category":"ssh_auth_failure","source_ip":"8.8.8.8"}))

if __name__ == "__main__": unittest.main()
