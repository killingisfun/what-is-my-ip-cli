#!/usr/bin/env python3
"""Check that a proxy exposes the expected public IP through FPLab."""

from __future__ import annotations

import argparse
import ipaddress
import json
import os
import sys
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

DEFAULT_ENDPOINT = "https://fplab.app/ip"
MAX_RESPONSE_BYTES = 64 * 1024


def parse_ip(value: str, field: str) -> str:
    try:
        return str(ipaddress.ip_address(value))
    except ValueError as error:
        raise argparse.ArgumentTypeError(f"{field} must be a valid IPv4 or IPv6 address") from error


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--expected", required=True, help="Expected proxy egress IPv4 or IPv6 address")
    parser.add_argument(
        "--endpoint",
        default=os.environ.get("FPLAB_IP_ENDPOINT", DEFAULT_ENDPOINT),
        help=f"FPLab-compatible endpoint (default: {DEFAULT_ENDPOINT})",
    )
    parser.add_argument("--timeout", type=float, default=10, help="Request timeout in seconds (default: 10)")
    args = parser.parse_args()

    try:
        expected = parse_ip(args.expected, "--expected")
    except argparse.ArgumentTypeError as error:
        parser.error(str(error))
    if args.timeout <= 0 or args.timeout > 60:
        parser.error("--timeout must be greater than 0 and at most 60 seconds")

    request = Request(args.endpoint, headers={"Accept": "application/json", "User-Agent": "fplab-proxy-check/1.0"})
    try:
        with urlopen(request, timeout=args.timeout) as response:
            if response.status != 200:
                print(json.dumps({"error": f"unexpected_http_status_{response.status}"}), file=sys.stderr)
                return 2
            raw = response.read(MAX_RESPONSE_BYTES + 1)
        if len(raw) > MAX_RESPONSE_BYTES:
            raise ValueError("response exceeds 64 KiB")
        payload = json.loads(raw)
        if not isinstance(payload, dict) or not isinstance(payload.get("ip"), str):
            raise ValueError("response is missing a string 'ip' field")
        observed = str(ipaddress.ip_address(payload["ip"]))
    except HTTPError as error:
        retry_after = error.headers.get("Retry-After")
        detail = {"error": f"http_{error.code}"}
        if retry_after:
            detail["retry_after"] = retry_after
        print(json.dumps(detail), file=sys.stderr)
        return 2
    except (URLError, TimeoutError, OSError, ValueError, json.JSONDecodeError) as error:
        print(json.dumps({"error": str(error)}), file=sys.stderr)
        return 2

    result = {
        "expected_ip": expected,
        "observed_ip": observed,
        "proxy_matches": observed == expected,
        "full_report": payload.get("full_report"),
    }
    print(json.dumps(result, separators=(",", ":")))
    return 0 if result["proxy_matches"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
