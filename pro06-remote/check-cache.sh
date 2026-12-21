#!/usr/bin/env bash
set -euo pipefail
ROOT=$(cd "$(dirname "$0")/.." && pwd)
source "$ROOT/scripts/common.sh"
WORK=$(mktemp -d)
trap 'rm -rf -- "$WORK"' EXIT
PATH_IN_REPO='junit/junit/4.13.2/junit-4.13.2.jar'
for i in 1 2; do
  echo "Загрузка $i"
  api -o "$WORK/junit-$i.jar" -w 'HTTP %{http_code}; время %{time_total} с\n' \
    "$ART_URL/maven-central/$PATH_IN_REPO"
done
cmp "$WORK/junit-1.jar" "$WORK/junit-2.jar"
api "$ART_URL/api/storage/maven-central-cache/$PATH_IN_REPO"
printf '\n'
