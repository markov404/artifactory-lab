#!/usr/bin/env bash
set -euo pipefail
ROOT=$(cd "$(dirname "$0")/.." && pwd)
source "$ROOT/scripts/common.sh"
api -X POST -H 'Content-Type: text/plain' \
  --data-binary "@$ROOT/task15-aql/${1:-all}.aql" "$ART_URL/api/search/aql"
