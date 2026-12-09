# VitalGuard Security Automation Engine

VitalGuard is a defensive, approval-gated security monitoring System. The Python engine and test suite are compatible with Windows and Linux, while the production security integrations target AlmaLinux 9. It collects authentication log events and critical-file changes, creates deduplicated structured incidents, records response actions, and produces reports.

## Platform support

| Capability | Windows | Linux / AlmaLinux 9 |
|---|---|---|
| Python engine and unit tests | Supported | Supported |
| File-integrity monitoring | Supported for configured files | Supported |
| Authentication log monitoring | Supported for configured text fixtures/logs | Supports configured `/var/log/secure` or `/var/log/auth.log` paths |
| firewalld IP blocking | Not available | Supported when firewalld and appropriate privileges are available |
| systemd service control | Not available | Supported through systemd |
| auditd, journald, Wazuh | Not available natively | Supported through Linux integration points |

Windows is suitable for development, testing, demonstrations, and report generation. Deploy the monitoring service on AlmaLinux or another supported Linux host to use Linux security services such as firewalld, auditd, journald, and systemd.

## Quick start on Linux

```bash
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt
PYTHONPATH=. .venv/bin/python -m unittest discover -s tests -v
PYTHONPATH=. .venv/bin/python main.py
```

## Quick start on Windows PowerShell

```powershell
py -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
$env:PYTHONPATH = "."
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
.\.venv\Scripts\python.exe main.py
```

On Windows, update `config/config.yaml` with Windows-readable paths or test-fixture paths. The default Linux paths may not exist and are safely skipped. The Windows process is therefore useful for validating the engine, file-integrity monitoring, detections, incidents, and reports, but it cannot perform Linux firewall, auditd, journald, or systemd actions.

If Telegram reports missing credentials, install the project dependencies into the same virtual environment used to start VitalGuard:

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

The default configuration is human-approval mode. A brute-force incident is recorded and queued as pending; it does not silently modify the firewall. Use a separately reviewed admin workflow to call `ResponseEngine.handle(incident, approved=True)`.

## Configuration and operation

Edit `config/config.yaml`. The initial file-integrity run establishes a baseline; later changes are reported and the trusted hash is never automatically replaced. Paths that do not exist are skipped, allowing local demonstrations on non-Linux hosts.

Reports can be generated with:

```python
from core.incident_manager import IncidentManager
from reports.report_generator import ReportGenerator
m = IncidentManager("state", "logs/vitalguard.jsonl")
r = ReportGenerator(m); r.write_json("report.json"); r.write_html("report.html")
```

### Cross-platform reporting test

Use the included safe demonstration script to generate sample incidents and verify both JSON and HTML reporting. It works on Windows and Linux and does not contact Telegram or execute firewall/service actions.

Windows PowerShell:

```powershell
.\.venv\Scripts\python.exe scripts\test_reporting.py
```

Linux:

```bash
.venv/bin/python scripts/test_reporting.py
```

Reports are written to `demo-report-output/security-report.json` and `demo-report-output/security-report.html`. To use another output directory on either platform, add `--output-dir path/to/output`.

Telegram uses `TELEGRAM_BOT_TOKEN` and `TELEGRAM_CHAT_ID`; unavailable Telegram does not stop collection. Secrets are never placed in YAML or source. When `notifications.telegram_enabled` is set to `true`, VitalGuard sends a startup status report, periodic status reports using `status_interval_seconds`, and a shutdown alert when it receives Ctrl+C or a service-stop signal. Set `notifications.shutdown_alert_enabled` to `false` to disable the shutdown alert.

Shutdown alerts cover graceful shutdown requests such as Ctrl+C and SIGTERM. A force-kill (`SIGKILL`), power loss, crash before the notification can be sent, or network outage cannot be reported synchronously by the process; use an external supervisor/heartbeat if those cases must also be detected.

### Telegram setup with `.env`

1. Create a bot through Telegram's official `@BotFather` and copy the bot token.
2. Send a message to the bot or add it to the intended group.
3. Obtain the destination chat ID.
4. Open the `.env` file in the project root and set the credentials:

```dotenv
TELEGRAM_BOT_TOKEN=your-bot-token
TELEGRAM_CHAT_ID=your-chat-id
```

5. Confirm `telegram_enabled: true` in `config/config.yaml` and start VitalGuard.

VitalGuard loads `.env` automatically through `python-dotenv`. The repository includes `.env.example` as a template. The real `.env` file is excluded by `.gitignore`; never commit the token to Git or paste it into source code.

The first report is sent when the service starts. Subsequent reports use the configured interval, which defaults to one hour. If credentials are missing or Telegram is unreachable, VitalGuard prints/logs the condition and continues monitoring.

### Telegram commands

When VitalGuard is running with Telegram enabled, send these commands from the configured administrator chat:

```text
/health  - returns host, platform, Python, disk, and uptime status
/report  - returns incident totals, severity counts, and the five latest incidents
```

Commands from any other chat are ignored. The command listener uses Telegram polling and does not expose an unauthenticated server-control interface.

## Wazuh integration boundary

Wazuh remains the authoritative SIEM. Feed its supported JSON alert output (commonly `/var/ossec/logs/alerts/alerts.json`) into an adapter that maps alert fields to VitalGuard events; the MVP deliberately does not assume an API version or invent endpoints. Validate the installed Wazuh version's official API/integration documentation before enabling it.

## Linux and AlmaLinux deployment

On AlmaLinux, review and approve configuration, create a dedicated `vitalguard` account, install dependencies with `scripts/install.sh`, then install `deploy/vitalguard.service` as `/etc/systemd/system/vitalguard.service`. Grant only the narrowly required privileges for reading logs, firewalld operations, and controlled service restarts. Run `scripts/health_check.sh` before enabling the service.

The Bash installation, hardening, health-check, and systemd scripts are intended for Linux. Do not run them from Windows PowerShell; use a Linux VM, WSL environment with the required services, or the target AlmaLinux server.

Hardening scripts should be applied in an isolated maintenance window after backups and administrator verification. This repository intentionally leaves host hardening changes as reviewable deployment work rather than silently changing SSH or firewall policy.

## Demonstration checklist

In an authorised isolated lab, append representative `Failed password ... from <test-ip>` lines to a fixture log, run the auth collector repeatedly to cross the configured threshold, inspect `state/incidents.jsonl`, and verify the response is pending approval. Change a copied critical fixture file to demonstrate SHA-256 tamper detection. Generate JSON/HTML reports. On AlmaLinux, execute an approved firewall action only against a lab IP and verify `firewall-cmd --list-rich-rules`, then remove the temporary rule.

## Scope and limitations

The shared event interface allows additional collectors for journald, auditd, process/port state, privileged-group changes, and Wazuh. The current MVP includes safe file/auth collectors, response adapters, and a Wazuh parser. No live AlmaLinux, Wazuh, firewalld, Telegram, or root environment was available during development, so those integrations are not claimed as live-tested. Platform-specific capabilities should be validated on the target Linux host before production use.
