# FPLab public IP tools

Small CLI examples that use the [FPLab public IP endpoint](https://fplab.app/ip) to inspect the network address visible to a script or proxy.

## Shell: print the observed address

Requires `curl`.

```sh
./get-public-ip.sh
```

Set `FPLAB_IP_ENDPOINT` to use another compatible endpoint during testing.

## Python: verify a proxy egress address

Uses only the Python standard library.

```sh
python3 verify-proxy-egress.py --expected 203.0.113.10
```

The command exits with status `0` when the observed IP matches, `1` on mismatch, and `2` when the request or response is invalid. This is useful in a deployment check after configuring an outbound proxy.

## Endpoint behavior

- Endpoint: `GET https://fplab.app/ip` (versioned path: `/api/v1/ip`)
- No API key is required.
- Default limit: 30 requests per minute per client IP, burst 10. A `429` response includes `Retry-After`.
- The endpoint reports the request's observed public IP. It does not look up arbitrary IPs supplied in query parameters.
- ASN and geolocation may be unavailable. Location fields are approximate and are not a reputation score.
- The endpoint does not create a scan or fingerprint report. On a geolocation cache miss, the service may send the caller IP to its configured geolocation provider. Standard proxy access logs may retain request metadata under the service's logging policy.

Use the service at a reasonable rate. These scripts make one request per invocation and do not retry automatically.
