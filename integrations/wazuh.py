import json

def parse_alert(alert):
    """Map a Wazuh JSON alert to VitalGuard's neutral event shape."""
    if isinstance(alert, str): alert = json.loads(alert)
    return {"category": "wazuh_alert", "source_ip": alert.get("data", {}).get("srcip"),
            "severity": alert.get("rule", {}).get("level"),
            "evidence": {"rule_id": alert.get("rule", {}).get("id"), "raw": alert}}
