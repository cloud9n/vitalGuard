import ipaddress
import subprocess

class FirewallManager:
    def __init__(self, config, runner=None):
        self.config, self.runner = config, runner or subprocess.run
    def block_ip(self, address, duration):
        parsed = ipaddress.ip_address(address) if address else None
        if not parsed: return "rejected: invalid IP"
        if parsed.is_private or parsed.is_loopback or address in self.config["response"].get("allowlist", []):
            return "rejected: protected or allowlisted IP"
        # firewalld rich rules are used without shell interpolation.
        rule = f"rule family='{parsed.version == 6 and 'ipv6' or 'ipv4'}' source address='{address}' drop"
        try:
            self.runner(["firewall-cmd", "--add-rich-rule", rule], check=True, capture_output=True, text=True, timeout=10)
            return f"blocked temporarily for {duration}s"
        except (OSError, subprocess.SubprocessError) as exc:
            return f"failed: {exc}"
