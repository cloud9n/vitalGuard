#!/usr/bin/env bash
set -euo pipefail
echo 'VitalGuard hardening report'
dnf check-update || [[ $? -eq 100 ]]
systemctl --failed || true
ss -tulpen || true
stat -c '%a %U:%G %n' /etc/passwd /etc/shadow /etc/group /etc/sudoers 2>/dev/null || true
