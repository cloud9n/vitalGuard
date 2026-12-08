import os, re
class AuthMonitor:
    FAILED = re.compile(r"(?:Failed password|authentication failure).*?(?:from\s+)?(?P<ip>\d{1,3}(?:\.\d{1,3}){3})?")
    def __init__(self, paths): self.paths, self.offsets = paths, {}
    def collect(self):
        events=[]
        for path in self.paths:
            try:
                with open(path, errors="replace") as f:
                    f.seek(self.offsets.get(path, 0))
                    for line in f:
                        match=self.FAILED.search(line)
                        if match: events.append({"category":"ssh_auth_failure", "source_ip":match.group("ip") or "unknown", "evidence":{"line":line.strip()}})
                    self.offsets[path]=f.tell()
            except OSError: pass
        return events
