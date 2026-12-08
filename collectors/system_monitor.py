class SystemMonitor:
    def __init__(self, critical_services=None): self.critical_services = critical_services or []
    def collect(self): return []  # Service checks are delegated to ServiceManager on AlmaLinux.
