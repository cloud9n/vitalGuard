#!/usr/bin/env bash
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
if [[ "$(. /etc/os-release 2>/dev/null; echo ${ID:-unknown})" != "almalinux" ]]; then echo 'Warning: designed for AlmaLinux 9; review before continuing.' >&2; fi
command -v python3 >/dev/null || { echo 'Python 3 is required'; exit 1; }
python3 -m venv "$ROOT/.venv"
"$ROOT/.venv/bin/pip" install -r "$ROOT/requirements.txt"
install -d -m 0750 "$ROOT/state" "$ROOT/logs"
echo "Installed dependencies. Review config and install systemd/vitalguard.service manually or with administrator approval."
