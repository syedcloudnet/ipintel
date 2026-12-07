# IPINTEL
### IP Address Intelligence & Enrichment CLI

A lightweight command-line tool for enriching IPv4 and IPv6 addresses with geolocation, ASN, ISP and network-organization information.

**Inspired by the fast multi-IP enrichment workflow network operations engineers use at the command line.**

> **Status:** Early development — v0.1.0. IPINTEL is an independent project and is not affiliated with Akamai. It does not reproduce or access Akamai's proprietary `es_pro` service or backend.

## Features

- Look up one IP or a list of addresses in a single invocation.
- IPv4 and IPv6 input validation.
- Country, region, city, ASN, ISP, organization and network domain fields when available.
- Human-readable table, CSV and JSON output.
- Read addresses from a file or standard input.
- SQLite cache to reduce repeat API requests.
- Standard-library implementation: no third-party Python packages required.
- Per-address errors are reported without hiding successful lookups.

## Quick start (macOS / Linux)

Requires Python 3.10 or newer.

```bash
git clone https://github.com/syedcloudnet/ipintel.git
cd ipintel
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -e .
```

Run a lookup:

```bash
ipintel 8.8.8.8 1.1.1.1
```

Choose an output format:

```bash
ipintel 8.8.8.8 1.1.1.1 --format json
ipintel 8.8.8.8 1.1.1.1 --format csv
```

Read a list from a file or pipe:

```bash
ipintel --file ips.txt
cat ips.txt | ipintel -
```

Disable cache or change its lifetime:

```bash
ipintel 8.8.8.8 --no-cache
ipintel 8.8.8.8 --cache-ttl 3600
```

## Example output

```text
IP Address       Country  Region  ASN        ISP / Organization
8.8.8.8          US       VA      AS15169    Google LLC
1.1.1.1          AU       NSW     AS13335    Cloudflare, Inc.
```

Example values are illustrative and may change. Actual results depend on the enrichment provider and its datasets.

## Data provider

The initial provider is [ipwho.is](https://ipwho.is/), accessed over HTTPS. IPINTEL requests geolocation and connection metadata from the provider. Provider availability, field coverage, rate limits and acceptable-use terms may change; consult the provider's current documentation and terms before operational or commercial use.

IPINTEL rejects private, loopback, link-local, multicast and reserved IP addresses before sending a request. It does not attempt to geolocate internal addresses.

## Privacy

- IP addresses supplied to the CLI are sent to the configured external enrichment provider unless a cached result is available.
- Successful results are cached locally in SQLite (default: `~/.cache/ipintel/cache.sqlite3`).
- Use `--no-cache` to avoid reading or writing the local cache.
- Do not submit customer or otherwise sensitive IP data unless you are authorized to share it with the selected provider.
- IPINTEL does not collect telemetry.

## Development

Run tests:

```bash
python -m unittest discover -s tests -v
```

See [docs/design.md](docs/design.md) for the data flow, limitations and privacy considerations.

## Disclaimer

IP geolocation and ASN attribution are estimates based on third-party datasets. They do not prove a user's physical location, identity, ownership or the actual path taken by network traffic. Use authoritative routing data and your organization's approved tools for operational decisions.
