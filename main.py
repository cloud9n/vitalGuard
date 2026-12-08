import time
import sys
import socket
from datetime import datetime, timezone
from core.config import load_config
from core.event_processor import EventProcessor
from core.incident_manager import IncidentManager
from core.monitor import Monitor
from core.response_engine import ResponseEngine
from core.threat_detector import ThreatDetector
from collectors.auth_monitor import AuthMonitor
from collectors.file_integrity import FileIntegrityCollector
from notifications.telegram import TelegramNotifier

def show_startup_banner(config):
    """Display a compact security-console banner on interactive startup."""
    cyan = "\033[96m"
    green = "\033[92m"
    dim = "\033[2m"
    reset = "\033[0m"
    # Modern Windows terminals support ANSI; avoid escape sequences when output is redirected.
    if not sys.stdout.isatty():
        cyan = green = dim = reset = ""
    print(f"""
{cyan}██╗   ██╗██╗████████╗ █████╗ ██╗      ██████╗ ██╗   ██╗ █████╗ ██████╗ ██████╗
██║   ██║██║╚══██╔══╝██╔══██╗██║     ██╔════╝ ██║   ██║██╔══██╗██╔══██╗██╔══██╗
██║   ██║██║   ██║   ███████║██║     ██║  ███╗██║   ██║███████║██████╔╝██║  ██║
╚██╗ ██╔╝██║   ██║   ██╔══██║██║     ██║   ██║██║   ██║██╔══██║██╔══██╗██║  ██║
 ╚████╔╝ ██║   ██║   ██║  ██║███████╗╚██████╔╝╚██████╔╝██║  ██║██║  ██║██████╔╝
  ╚═══╝  ╚═╝   ╚═╝   ╚═╝  ╚═╝╚══════╝ ╚═════╝  ╚═════╝ ╚═╝  ╚═╝╚═╝  ╚═╝╚═════╝{reset}
{dim}             SECURITY AUTOMATION ENGINE{reset}

{green}[+] STATUS     : MONITORING ACTIVE{reset}
{green}[+] HOST       : {socket.gethostname()}{reset}
{green}[+] STARTED    : {datetime.now(timezone.utc).isoformat()}{reset}
{green}[+] APPROVAL   : {'REQUIRED FOR HIGH-IMPACT ACTIONS' if config['app'].get('approval_mode', True) else 'AUTOMATED'}{reset}
{dim}    Press Ctrl+C to stop VitalGuard safely.{reset}
""")

def build_engine(config_path="config/config.yaml"):
    config=load_config(config_path); incidents=IncidentManager(config["app"]["state_dir"], config["app"]["log_file"])
    detector=ThreatDetector(config, incidents); response=ResponseEngine(config, incidents)
    collectors=[AuthMonitor(config["monitoring"].get("auth_log_paths", [])), FileIntegrityCollector(config["monitoring"].get("critical_files", []), config["app"]["state_dir"])]
    return Monitor(collectors, EventProcessor(detector,response))

if __name__ == "__main__":
    config = load_config()
    show_startup_banner(config)
    monitor = build_engine()
    incidents = IncidentManager(config["app"]["state_dir"], config["app"]["log_file"])
    telegram = TelegramNotifier()
    telegram_enabled = config.get("notifications", {}).get("telegram_enabled", False) and telegram.configured
    last_status = 0
    if telegram_enabled:
        telegram.send_status(socket.gethostname(), incidents, config["app"].get("approval_mode", True))
        last_status = time.monotonic()
    elif config.get("notifications", {}).get("telegram_enabled", False):
        print("[!] Telegram is enabled but TELEGRAM_BOT_TOKEN or TELEGRAM_CHAT_ID is missing.")
    try:
        while True:
            monitor.run_once()
            status_interval = config.get("notifications", {}).get("status_interval_seconds", 3600)
            if telegram_enabled and time.monotonic() - last_status >= status_interval:
                telegram.send_status(socket.gethostname(), incidents, config["app"].get("approval_mode", True))
                last_status = time.monotonic()
            time.sleep(config["app"].get("poll_interval_seconds", 10))
    except KeyboardInterrupt:
        print("\nVitalGuard stopped safely.")
