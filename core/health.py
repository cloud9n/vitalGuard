import os
import platform
import shutil
import time

def _uptime_seconds():
    try:
        with open("/proc/uptime", encoding="utf-8") as stream:
            return float(stream.read().split()[0])
    except (OSError, ValueError, IndexError):
        return None

def server_health(state_dir):
    disk = shutil.disk_usage(os.path.abspath(state_dir))
    uptime = _uptime_seconds()
    free_percent = round((disk.free / disk.total) * 100, 1) if disk.total else 0
    return {
        "status": "CRITICAL" if free_percent < 5 else "WARNING" if free_percent < 10 else "HEALTHY",
        "platform": platform.platform(),
        "hostname": platform.node(),
        "python": platform.python_version(),
        "disk_free_gb": round(disk.free / (1024 ** 3), 2),
        "disk_free_percent": free_percent,
        "uptime_hours": round(uptime / 3600, 1) if uptime is not None else None,
        "checked_at": time.strftime("%Y-%m-%d %H:%M:%S %Z"),
    }
