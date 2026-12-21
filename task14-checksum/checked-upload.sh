#!/usr/bin/env bash
set -euo pipefail
ROOT=$(cd "$(dirname "$0")/.." && pwd)
source "$ROOT/scripts/common.sh"
FILE="${1:-$ROOT/task06-build-app/myapp-1.0.1.tar.gz}"
SUM="${SUM:-$(checksum "$FILE")}"
# Для эксперимента с неверной суммой сохраняем тело ответа HTTP 409.
curl --connect-timeout 10 --max-time 120 -sS -u "$ART_USER:$PASSWORD" \
  -H "X-Checksum-Sha256:$SUM" -T "$FILE" -w '\nHTTP-код: %{http_code}\n' \
  "$ART_URL/$REPO/myapp/1.0.1-checked/myapp-1.0.1.tar.gz"
