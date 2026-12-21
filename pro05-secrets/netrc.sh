#!/usr/bin/env bash
set -euo pipefail
# NETRC_FILE позволяет не менять личный ~/.netrc.
: "${NETRC_FILE:?Задайте путь к файлу netrc с правами 600}"
ART_URL="${ART_URL:-http://localhost:8081/artifactory}"
curl -fsS --netrc-file "$NETRC_FILE" "$ART_URL/api/repositories"
