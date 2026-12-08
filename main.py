import time
from core.config import load_config
from core.event_processor import EventProcessor
from core.incident_manager import IncidentManager
from core.monitor import Monitor
from core.response_engine import ResponseEngine
from core.threat_detector import ThreatDetector
from collectors.auth_monitor import AuthMonitor
from collectors.file_integrity import FileIntegrityCollector

def build_engine(config_path="config/config.yaml"):
    config=load_config(config_path); incidents=IncidentManager(config["app"]["state_dir"], config["app"]["log_file"])
    detector=ThreatDetector(config, incidents); response=ResponseEngine(config, incidents)
    collectors=[AuthMonitor(config["monitoring"].get("auth_log_paths", [])), FileIntegrityCollector(config["monitoring"].get("critical_files", []), config["app"]["state_dir"])]
    return Monitor(collectors, EventProcessor(detector,response))

if __name__ == "__main__":
    monitor=build_engine()
    while True:
        monitor.run_once(); time.sleep(10)
