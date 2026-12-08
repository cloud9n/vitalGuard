#!/usr/bin/env bash
set -euo pipefail
firewall-cmd --state >/dev/null || systemctl enable --now firewalld
firewall-cmd --permanent --add-service=ssh
firewall-cmd --reload
