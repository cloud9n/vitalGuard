#!/usr/bin/env bash
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
echo "This removes only VitalGuard's service and application files; security configurations are not changed."
sudo systemctl disable --now vitalguard.service 2>/dev/null || true
sudo rm -f /etc/systemd/system/vitalguard.service
sudo systemctl daemon-reload
echo "Service removed. Preserve or review $ROOT/state and $ROOT/logs before manual removal."
