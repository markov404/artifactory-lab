#!/usr/bin/env bash
set -euo pipefail
ART_URL="${ART_URL:-http://localhost:8081/artifactory}"
ART_URL="${ART_URL%/}"
ART_USER="${ART_USER:-admin}"
REPO="${ART_REPO:-myapp-local}"
PYTHON="${PYTHON:-python}"
PASSWORD="${ART_PASSWORD:?Задайте переменную ART_PASSWORD}"

api() {
  curl --connect-timeout 10 --max-time 120 -fsS -u "$ART_USER:$PASSWORD" "$@"
}

check_version() {
  [[ "$1" =~ ^[0-9]+\.[0-9]+\.[0-9]+$ ]] || {
    echo "Версия должна иметь вид X.Y.Z: $1" >&2
    return 1
  }
}

versions() {
  api "$ART_URL/api/storage/$REPO/myapp/" |
    "$PYTHON" -c 'import json,re,sys; data=json.load(sys.stdin); print("\n".join(c["uri"].lstrip("/") for c in data["children"] if c.get("folder") and re.fullmatch(r"/[0-9]+\.[0-9]+\.[0-9]+",c["uri"])))' |
    tr -d '\r' | sed '/^$/d' | sort -V
}

checksum() {
  sha256sum "$1" | cut -d ' ' -f1
}

remote_checksum() {
  api "$ART_URL/api/storage/$1" |
    "$PYTHON" -c 'import json,sys; print(json.load(sys.stdin)["checksums"]["sha256"])' | tr -d '\r'
}
