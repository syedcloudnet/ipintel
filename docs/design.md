# IPINTEL Design Notes

## Data flow

1. The CLI accepts command-line values, a text file or standard input.
2. Each token is parsed with Python's `ipaddress` module.
3. Non-global addresses are rejected locally and are not sent to the provider.
4. A successful cached result is returned when available.
5. Otherwise, the provider adapter sends an HTTPS request to ipwho.is.
6. The response is normalized into the provider-independent `IPRecord` model.
7. Results are rendered as a terminal table, CSV or JSON.

## Provider contract

The initial adapter uses the ipwho.is HTTPS endpoint. The adapter is isolated in `provider.py` so another provider can be added without changing the CLI output model. Provider response fields can be missing; the normalizer therefore treats optional fields as empty strings.

Check the provider's current rate limits, terms and permitted use before relying on it. This project intentionally does not promise unlimited or commercial API access.

## Cache

Successful records are stored in a local SQLite database for a configurable TTL (default 24 hours). Failed lookups are not cached. Use `--no-cache` to disable caching. The cache is local to the machine and should be treated as operational data.

## Privacy and security

The IP address is sent to the external enrichment provider for uncached lookups. Do not submit customer or sensitive IP addresses unless policy and authorization allow it. No credentials are required by the initial provider adapter. Do not add API tokens to source control if a future provider requires them; use environment variables or a local secrets manager.

## Interpretation limits

Geolocation is approximate. Country, region and city fields are dataset estimates, not proof of a user's location. ASN and organization attribution identify network registration or provider-reported connection metadata; they do not prove who controls a host or who generated traffic. An IP address can be reassigned, shared, proxied or announced by a different organization.

## Planned improvements

- Provider selection and provider fallback.
- Optional authenticated providers (API key supplied through environment).
- Concurrent lookups with rate-aware throttling.
- Cache inspection and purge commands.
- Bulk export and richer filtering.
- IPv6-specific tests and fixture coverage.
