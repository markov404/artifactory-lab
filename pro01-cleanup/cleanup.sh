#!/usr/bin/env bash
set -euo pipefail
ROOT=$(cd "$(dirname "$0")/.." && pwd)
source "$ROOT/scripts/common.sh"
KEEP="${KEEP:-2}"
[[ "$KEEP" =~ ^[1-9][0-9]*$ ]] || { echo 'KEEP должен быть положительным целым' >&2; exit 1; }
list=$(versions)
total=$(printf '%s\n' "$list" | sed '/^$/d' | wc -l | tr -d ' ')
echo "Найдено версий: $total, оставляем последние $KEEP"
if (( total <= KEEP )); then
  echo 'Удалять нечего'
  exit 0
fi
to_delete=$(printf '%s\n' "$list" | head -n "$((total - KEEP))")
while IFS= read -r v; do
  api -X DELETE -o /dev/null "$ART_URL/$REPO/myapp/$v/"
  echo "Удалено: $v"
done <<< "$to_delete"
