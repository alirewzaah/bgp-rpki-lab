#!/usr/bin/env bash
# Full before/after demo for class presentation
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
cd "$ROOT"

step() { echo; echo "===== $1 ====="; read -r -p "Enter بزن تا ادامه بدی... " _; }

step "1) وضعیت سالم: فقط Origin اعلان می‌کند"
bash scripts/hijack-off.sh || true
bash scripts/rov-off.sh || true
sleep 2
bash scripts/status.sh
echo "انتظار: صفحه Origin Server"

step "2) حمله Subprefix Hijack بدون ROV"
bash scripts/hijack-on.sh
sleep 3
bash scripts/status.sh
echo "انتظار: You've been hijacked + مسیر /25 در جدول BGP"

step "3) روشن کردن ROV (رد کردن Invalid)"
bash scripts/rov-on.sh
sleep 3
bash scripts/status.sh
echo "انتظار: برگشت به Origin Server و حذف/Invalid شدن /25"

echo
echo "دمو تمام شد. برای پاک‌سازی: containerlab destroy -t topology.clab.yml"
