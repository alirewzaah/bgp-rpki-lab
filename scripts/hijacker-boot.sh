#!/bin/bash
set -euo pipefail
# Find the interface that has 10.66.0.1 and add the hijacked prefix address.
IFACE=$(ip -o -4 addr show | awk '/10\.66\.0\.1/{print $2; exit}')
if [ -n "${IFACE:-}" ]; then
  ip addr replace 203.0.113.1/25 dev "$IFACE"
  echo "[hijacker-boot] added 203.0.113.1/25 on $IFACE"
else
  echo "[hijacker-boot] WARN: 10.66.0.1 iface not found yet"
  ip -o -4 addr show || true
fi
