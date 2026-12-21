#!/usr/bin/env bash
set -euo pipefail
ROOT=$(cd "$(dirname "$0")/.." && pwd)
source "$ROOT/scripts/common.sh"
latest=$(versions | tail -n 1)
[[ -n "$latest" ]] || { echo 'Нет опубликованных версий' >&2; exit 1; }
echo "Последняя версия: $latest"
file="myapp-$latest.tar.gz"
WORK=$(mktemp -d)
trap 'rm -rf -- "$WORK"' EXIT
path="$REPO/myapp/$latest/$file"
api -o "$WORK/$file" "$ART_URL/$path"
[[ "$(checksum "$WORK/$file")" == "$(remote_checksum "$path")" ]] || {
  echo 'Ошибка SHA-256' >&2; exit 1;
}
mkdir "$WORK/unpacked"
tar -xzf "$WORK/$file" -C "$WORK/unpacked"
ACTUAL=$(tr -d '\r\n' < "$WORK/unpacked/VERSION")
[[ "$ACTUAL" == "$latest" ]] || { echo "VERSION в архиве: $ACTUAL, ожидалась $latest" >&2; exit 1; }
[[ -f "$WORK/unpacked/main.py" ]] || { echo 'Нет main.py' >&2; exit 1; }
"$PYTHON" "$WORK/unpacked/main.py"
# Каталог назначения фиксирован внутри репозитория.
DEST="$ROOT/pro03-deploy/deploy"
rm -rf -- "$DEST"
mv "$WORK/unpacked" "$DEST"
echo "Развёрнута версия: $(cat "$DEST/VERSION")"
