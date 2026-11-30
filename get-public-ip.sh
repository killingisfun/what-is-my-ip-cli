#!/usr/bin/env sh
set -eu

endpoint=${FPLAB_IP_ENDPOINT:-https://fplab.app/ip}
format=json
curl_family=

while [ "$#" -gt 0 ]; do
  case "$1" in
    --ip-only) format=ip ;;
    --json) format=json ;;
    --ipv4) curl_family=-4 ;;
    --ipv6) curl_family=-6 ;;
    --endpoint)
      [ "$#" -ge 2 ] || { echo '--endpoint requires a URL' >&2; exit 2; }
      endpoint=$2
      shift
      ;;
    --help|-h)
      cat <<'USAGE'
Usage: get-public-ip.sh [--ip-only|--json] [--ipv4|--ipv6] [--endpoint URL]

Print the public IP address seen by the FPLab endpoint. Set FPLAB_IP_ENDPOINT
to use another compatible endpoint. --ip-only extracts the address with sed.
USAGE
      exit 0
      ;;
    *) echo "Unknown option: $1" >&2; exit 2 ;;
  esac
  shift
done

command -v curl >/dev/null 2>&1 || { echo 'curl is required' >&2; exit 2; }

fetch_response() {
  if [ -n "$curl_family" ]; then
    curl "$curl_family" --fail --silent --show-error \
      --connect-timeout 3 --max-time 10 --header 'Accept: application/json' "$endpoint"
  else
    curl --fail --silent --show-error \
      --connect-timeout 3 --max-time 10 --header 'Accept: application/json' "$endpoint"
  fi
}

response=$(fetch_response)

if [ "$format" = ip ]; then
  ip=$(printf '%s' "$response" | sed -n 's/.*"ip"[[:space:]]*:[[:space:]]*"\([^"]*\)".*/\1/p')
  case "$ip" in
    ''|*[!0-9A-Fa-f:.]*) echo 'The endpoint response did not contain a valid IP address.' >&2; exit 2 ;;
  esac
  printf '%s\n' "$ip"
else
  printf '%s\n' "$response"
fi
