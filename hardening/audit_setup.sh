#!/usr/bin/env bash
set -euo pipefail
systemctl enable --now auditd
cat >/etc/audit/rules.d/vitalguard.rules <<'EOF'
-w /etc/passwd -p wa -k identity
-w /etc/shadow -p wa -k identity
-w /etc/sudoers -p wa -k scope
EOF
augenrules --load
