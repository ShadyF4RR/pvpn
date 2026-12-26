#!/usr/bin/env bash
# Installs the pvpn command for the current user (Linux/macOS).
# Afterwards you can type:  pvpn guest servers   /   pvpn connect NL
set -euo pipefail
cd "$(dirname "$0")"

if command -v pipx >/dev/null 2>&1; then
  pipx install .
elif command -v pip3 >/dev/null 2>&1; then
  pip3 install --user .
else
  python3 -m pip install --user .
fi

if command -v pvpn >/dev/null 2>&1; then
  pvpn --version
  echo "Installed. Try: pvpn guest servers"
else
  echo "pvpn was installed to ~/.local/bin (pip --user)."
  echo "Make sure ~/.local/bin is on your PATH, then run: pvpn guest servers"
fi
