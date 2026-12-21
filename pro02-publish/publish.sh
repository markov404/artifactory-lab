#!/usr/bin/env bash
set -euo pipefail
ROOT=$(cd "$(dirname "$0")/.." && pwd)
source "$ROOT/scripts/common.sh"
VERSION="${1:?Использование: publish.sh <версия>}"
check_version "$VERSION"
APP_DIR="${APP_DIR:-$ROOT/pro02-publish/myapp}"
if [[ ! -f "$APP_DIR/main.py" || ! -f "$APP_DIR/VERSION" ]]; then
  echo "Ошибка публикации: нет myapp/main.py или myapp/VERSION в $APP_DIR" >&2
  exit 1
fi
ACTUAL=$(tr -d '\r\n' < "$APP_DIR/VERSION")
if [[ "$ACTUAL" != "$VERSION" ]]; then
  echo "Ошибка публикации: запрошена $VERSION, а в myapp/VERSION указана $ACTUAL" >&2
  exit 1
fi
WORK=$(mktemp -d)
trap 'rm -rf -- "$WORK"' EXIT
ART_NAME="myapp-$VERSION.tar.gz"
tar -czf "$WORK/$ART_NAME" -C "$APP_DIR" .
SUM=$(checksum "$WORK/$ART_NAME")
if ! CODE=$(curl --connect-timeout 10 --max-time 120 -sS -u "$ART_USER:$PASSWORD" \
  -o "$WORK/response.json" -w '%{http_code}' \
  -H "X-Checksum-Sha256:$SUM" -T "$WORK/$ART_NAME" \
  "$ART_URL/$REPO/myapp/$VERSION/$ART_NAME"); then
  echo 'Ошибка публикации: нет соединения с Artifactory' >&2
  exit 1
fi
if [[ "$CODE" != 201 ]]; then
  echo "Ошибка публикации: HTTP $CODE" >&2
  cat "$WORK/response.json" >&2
  exit 1
fi
api -o "$WORK/download.tar.gz" "$ART_URL/$REPO/myapp/$VERSION/$ART_NAME"
[[ "$(checksum "$WORK/download.tar.gz")" == "$SUM" ]] || {
  echo 'Ошибка: SHA-256 после скачивания не совпадает' >&2; exit 1;
}
echo "Опубликовано: $REPO/myapp/$VERSION/$ART_NAME (HTTP $CODE)"
echo "SHA-256: $SUM; обратное скачивание проверено"
