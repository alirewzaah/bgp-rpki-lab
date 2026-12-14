#!/usr/bin/env bash
set -euo pipefail
echo "[demo] Enabling ROV on validator + transit (reject RPKI-invalid)..."

docker exec clab-bgp-rpki-validator vtysh -c 'configure terminal' \
  -c 'router bgp 65001' \
  -c 'address-family ipv4 unicast' \
  -c 'neighbor 10.1.3.2 route-map RPKI-IN in' \
  -c 'end' \
  -c 'clear ip bgp * soft in' \
  -c 'write memory'

docker exec clab-bgp-rpki-transit vtysh -c 'rpki start' || true
docker exec clab-bgp-rpki-transit vtysh -c 'configure terminal' \
  -c 'router bgp 65000' \
  -c 'address-family ipv4 unicast' \
  -c 'neighbor 10.1.1.1 route-map RPKI-IN in' \
  -c 'neighbor 10.1.2.1 route-map RPKI-IN in' \
  -c 'neighbor 10.1.3.1 route-map RPKI-IN in' \
  -c 'end' \
  -c 'clear ip bgp * soft in' \
  -c 'write memory'

echo "[demo] ROV is ON."
