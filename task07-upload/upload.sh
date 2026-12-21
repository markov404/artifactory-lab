#!/usr/bin/env bash
set -euo pipefail
ROOT=$(cd "$(dirname "$0")/.." && pwd)
source "$ROOT/scripts/common.sh"
VERSION="${1:-1.0.0}"
check_version "$VERSION"
FILE="${2:-$ROOT/task06-build-app/myapp-$VERSION.tar.gz}"
api -T "$FILE" "$ART_URL/$REPO/myapp/$VERSION/myapp-$VERSION.tar.gz"
printf '\n'
