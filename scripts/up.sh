#!/bin/bash
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
cd "$ROOT"
find scripts -type f -name '*.sh' -exec sed -i 's/\r$//' {} +
chmod +x scripts/*.sh
docker compose up -d
echo "Waiting 20s for FRR/BGP..."
sleep 20
bash scripts/status.sh || true
echo "UP DONE"
