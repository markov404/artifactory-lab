#!/usr/bin/env bash
set -euo pipefail
ROOT=$(cd "$(dirname "$0")/.." && pwd)
source "$ROOT/scripts/common.sh"
: "${DEVELOPER_PASSWORD:?Задайте DEVELOPER_PASSWORD}"
WORK=$(mktemp -d)
trap 'rm -rf -- "$WORK"' EXIT
printf 'test\n' > "$WORK/test.txt"
URL="$ART_URL/$REPO/developer-test/test.txt"
UPLOAD=$(curl -sS -u "developer:$DEVELOPER_PASSWORD" -T "$WORK/test.txt" -o "$WORK/upload.json" -w '%{http_code}' "$URL")
DELETE=$(curl -sS -u "developer:$DEVELOPER_PASSWORD" -X DELETE -o "$WORK/delete.json" -w '%{http_code}' "$URL")
echo "Загрузка developer: HTTP $UPLOAD"
echo "Удаление developer: HTTP $DELETE"
cat "$WORK/delete.json"
printf '\n'
[[ "$UPLOAD" == 201 && "$DELETE" == 403 ]] || exit 1
# После отказа файл должен остаться доступен.
api -o "$WORK/read.txt" "$URL"
cmp "$WORK/test.txt" "$WORK/read.txt"
api -X DELETE "$ART_URL/$REPO/developer-test/"
echo 'Временный файл удалён администратором'
