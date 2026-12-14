#!/bin/sh
set -eu
IFACE=$(ip -o -4 addr show | awk '/10\.66\.0\.10/{print $2; exit}')
if [ -n "${IFACE:-}" ]; then
  ip addr replace 203.0.113.10/25 dev "$IFACE"
  echo "[decoy-boot] added 203.0.113.10/25 on $IFACE"
else
  echo "[decoy-boot] WARN: 10.66.0.10 iface not found"
  ip -o -4 addr show || true
fi
