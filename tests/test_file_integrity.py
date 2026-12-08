import os, tempfile, unittest
from collectors.file_integrity import FileIntegrityCollector

class IntegrityTests(unittest.TestCase):
    def test_baseline_is_not_overwritten_after_change(self):
        with tempfile.TemporaryDirectory() as d:
            target=os.path.join(d,"critical.conf")
            with open(target,"w") as f: f.write("safe")
            collector=FileIntegrityCollector([target],d); self.assertEqual(collector.collect(),[])
            baseline=collector.baseline[target]["sha256"]
            with open(target,"w") as f: f.write("changed")
            events=collector.collect(); self.assertEqual(events[0]["previous_hash"],baseline)
            self.assertEqual(collector.baseline[target]["sha256"],baseline)

if __name__ == "__main__": unittest.main()
