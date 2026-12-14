#!/usr/bin/env bash
set -euo pipefail

echo "========== BGP on validator =========="
docker exec clab-bgp-rpki-validator vtysh -c "show bgp ipv4 unicast"

echo
echo "========== RPKI cache / VRP =========="
docker exec clab-bgp-rpki-validator vtysh -c "show rpki prefix-table" || true
docker exec clab-bgp-rpki-validator vtysh -c "show rpki cache-connection" || true

echo
echo "========== Client HTTP check =========="
docker exec clab-bgp-rpki-client curl -s --max-time 3 http://203.0.113.10 || echo "(no HTTP response)"
echo
