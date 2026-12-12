#!/usr/bin/env bash
# GH-1894 manual smoke wrapper: bash smoke.sh <harness checkout> <base commit>
# Example: bash TESTS-RESULTS/2026-12-08+GH-1894/smoke.sh "$PWD" "$(git merge-base HEAD origin/development)"
set -euo pipefail
HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
exec python3 "$HERE/smoke.py" "${1:?harness checkout}" "${2:?base commit}"
