#!/usr/bin/env bash
set -euo pipefail

/usr/local/lib/macos/vm-running.sh
scheme=https
[ "${SELKIES_ENABLE_HTTPS:-true}" != false ] || scheme=http
curl --fail --insecure --max-time 3 --silent "$scheme://127.0.0.1:${SELKIES_PORT:-8080}/api/health" >/dev/null
