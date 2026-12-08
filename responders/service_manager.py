import subprocess
class ServiceManager:
    def __init__(self, runner=None): self.runner = runner or subprocess.run
    def restart(self, service):
        if not service or any(c not in "abcdefghijklmnopqrstuvwxyz0123456789@_.-" for c in service): return "rejected: invalid service"
        try:
            self.runner(["systemctl", "restart", service], check=True, capture_output=True, text=True, timeout=20)
            return "restart succeeded"
        except (OSError, subprocess.SubprocessError) as exc: return f"restart failed: {exc}"
