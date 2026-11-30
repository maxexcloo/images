#!/usr/bin/env bash
set -euo pipefail

/usr/local/lib/macos/vm-running.sh
scheme=https
[ "$SELKIES_ENABLE_HTTPS" != false ] || scheme=http
curl --fail --insecure --max-time 3 --silent "$scheme://127.0.0.1:$SELKIES_PORT/api/health" >/dev/null
