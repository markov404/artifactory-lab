#!/usr/bin/env bash
set -euo pipefail
ROOT=$(cd "$(dirname "$0")/.." && pwd)
source "$ROOT/scripts/common.sh"
api -o /dev/null -w 'HTTP %{http_code}\n' \
  "$ART_URL/myapp-all/junit/junit/4.13.2/junit-4.13.2.jar"
