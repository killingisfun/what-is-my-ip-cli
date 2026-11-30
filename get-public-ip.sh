#!/usr/bin/env sh
set -eu

endpoint=${FPLAB_IP_ENDPOINT:-https://fplab.app/ip}

command -v curl >/dev/null 2>&1 || { echo 'curl is required' >&2; exit 2; }

exec curl --fail --silent --show-error \
  --connect-timeout 3 \
  --max-time 10 \
  --header 'Accept: application/json' \
  "$endpoint"
