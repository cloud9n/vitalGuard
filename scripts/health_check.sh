#!/usr/bin/env bash
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
python3 -c "import sys; sys.path.insert(0, '$ROOT'); from core.config import load_config; load_config('$ROOT/config/config.yaml'); print('VitalGuard configuration: OK')"
command -v firewall-cmd >/dev/null 2>&1 && echo 'firewalld: available' || echo 'firewalld: unavailable (required only for blocking)'
command -v systemctl >/dev/null 2>&1 && echo 'systemd: available' || echo 'systemd: unavailable'
