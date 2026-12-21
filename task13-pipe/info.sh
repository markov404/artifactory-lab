#!/usr/bin/env bash
set -euo pipefail
ROOT=$(cd "$(dirname "$0")/.." && pwd)
source "$ROOT/scripts/common.sh"
api "$ART_URL/api/storage/$REPO/myapp/1.0.0/myapp-1.0.0.tar.gz" \
  | grep '"sha256"' | cut -d'"' -f4 | sort -u
