#!/usr/bin/env bash
set -euo pipefail
echo "[demo] Disabling hijack announcement..."
docker exec clab-bgp-rpki-hijacker vtysh -c 'configure terminal' \
  -c 'router bgp 65020' \
  -c 'address-family ipv4 unicast' \
  -c 'no network 203.0.113.0/25' \
  -c 'end' \
  -c 'write memory'
echo "[demo] Hijack announcement is OFF."
