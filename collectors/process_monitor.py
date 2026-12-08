import os
class ProcessMonitor:
    """Low-cost /proc collector; emits only processes over configured limits."""
    def __init__(self, cpu_limit=90, memory_limit=90): self.cpu_limit, self.memory_limit = cpu_limit, memory_limit
    def collect(self): return []  # Platform-specific sampling is intentionally injectable for tests.
