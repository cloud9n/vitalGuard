from responders.firewall_manager import FirewallManager
from responders.service_manager import ServiceManager

class ResponseEngine:
    def __init__(self, config, incidents, firewall=None, services=None):
        self.config, self.incidents = config, incidents
        self.firewall = firewall or FirewallManager(config)
        self.services = services or ServiceManager()

    def handle(self, incident, approved=False):
        category = incident["category"]
        policies = self.config.get("response_policies", {}).get(category, {})
        needs_approval = self.config["app"].get("approval_mode", True) or policies.get("require_approval", True)
        if needs_approval and not approved:
            return self.incidents.action(incident, "pending_approval", "No action executed", False)
        if category == "ssh_brute_force":
            result = self.firewall.block_ip(incident.get("source_ip"), self.config["response"].get("block_duration_seconds", 3600))
            return self.incidents.action(incident, "block_ip", result, approved)
        if category == "security_service_failure":
            result = self.services.restart(incident["evidence"].get("service"))
            return self.incidents.action(incident, "restart_service", result, approved)
        return self.incidents.action(incident, "notify_only", "Evidence preserved; administrator review required", approved)
