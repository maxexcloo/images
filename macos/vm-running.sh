#!/usr/bin/env bash
set -euo pipefail

/usr/lib/reims/bin/reims-ctl list --json | python3 -c '
import json
import sys

running = any(vm["name"] == "mac" and vm["state"] == "running" for vm in json.load(sys.stdin))
sys.exit(not running)
'
