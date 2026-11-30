# What is my public IP? A small CLI

`get-public-ip.sh` prints the public IP address that an HTTP service sees for your request. It is useful when checking a VPN, a proxy, or the network route used by a terminal.

The script uses the [FPLab public IP endpoint](https://fplab.app/ip), which returns JSON with the observed address and optional network details.

## Requirements

- `curl`
- `sed` for `--ip-only` (included with Git Bash, WSL, and common Unix systems)

## Usage

```sh
chmod +x get-public-ip.sh
./get-public-ip.sh
```

By default, the command prints the complete JSON response. Print only the address for shell scripts:

```sh
./get-public-ip.sh --ip-only
```

Force an IPv4 or IPv6 connection when the current network supports it:

```sh
./get-public-ip.sh --ipv4 --ip-only
./get-public-ip.sh --ipv6 --ip-only
```

Set `FPLAB_IP_ENDPOINT` or pass `--endpoint URL` to use a compatible endpoint during development:

```sh
FPLAB_IP_ENDPOINT=https://fplab.app/ip ./get-public-ip.sh --ip-only
```

The request has a 3 second connection timeout and a 10 second total timeout. The script does not retry automatically.

## Notes

The endpoint reports the address seen for this request. A result can differ from what another application sees if it uses a different proxy, VPN, or network route. Country and ASN details may be unavailable; location is approximate.

The endpoint does not create a browser scan or fingerprint report. On a geolocation cache miss, the service may send the caller IP to its configured geolocation provider. Standard proxy access logs may retain request metadata under the service's logging policy.

For browser fingerprint and privacy checks, see the [FPLab report](https://fplab.app/en).

## License

MIT. See [LICENSE](LICENSE).
