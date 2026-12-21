#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
VERSION="${1:-1.0.0}"
[[ "$VERSION" =~ ^[0-9]+\.[0-9]+\.[0-9]+$ ]] || { echo 'Нужна версия X.Y.Z' >&2; exit 1; }
mkdir -p myapp
printf "print('hello from myapp v%s')\n" "$VERSION" > myapp/main.py
printf '%s\n' "$VERSION" > myapp/VERSION
tar -czf "myapp-$VERSION.tar.gz" -C myapp .
tar -tzf "myapp-$VERSION.tar.gz"
