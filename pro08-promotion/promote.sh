#!/usr/bin/env bash
set -euo pipefail
ROOT=$(cd "$(dirname "$0")/.." && pwd)
source "$ROOT/scripts/common.sh"
VERSION="${1:-1.2.0}"
check_version "$VERSION"
WORK=$(mktemp -d)
trap 'rm -rf -- "$WORK"' EXIT
PATH_IN_REPO="myapp/$VERSION/myapp-$VERSION.tar.gz"
DEV=$(remote_checksum "myapp-dev-local/$PATH_IN_REPO")
api -o "$WORK/promo.tar.gz" "$ART_URL/myapp-dev-local/$PATH_IN_REPO"
[[ "$(checksum "$WORK/promo.tar.gz")" == "$DEV" ]] || { echo 'Ошибка SHA-256 dev' >&2; exit 1; }
api -H "X-Checksum-Sha256:$DEV" -T "$WORK/promo.tar.gz" \
  "$ART_URL/myapp-prod-local/$PATH_IN_REPO"
PROD=$(remote_checksum "myapp-prod-local/$PATH_IN_REPO")
api -o "$WORK/prod.tar.gz" "$ART_URL/myapp-prod-local/$PATH_IN_REPO"
cmp "$WORK/promo.tar.gz" "$WORK/prod.tar.gz"
printf '\nDEV : %s\nPROD: %s\n' "$DEV" "$PROD"
[[ "$DEV" == "$PROD" ]]
