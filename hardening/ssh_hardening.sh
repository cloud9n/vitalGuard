#!/usr/bin/env bash
set -euo pipefail
CONF=/etc/ssh/sshd_config
cp -a "$CONF" "$CONF.vitalguard.$(date +%s).bak"
grep -q '^PermitRootLogin no' "$CONF" || echo 'PermitRootLogin no' >> "$CONF"
sshd -t
systemctl reload sshd
