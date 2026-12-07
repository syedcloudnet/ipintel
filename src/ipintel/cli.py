"""Command-line interface for IPINTEL."""

import argparse
import csv
import json
import sys
from typing import Iterable

from .cache import ResultCache
from .models import IPRecord
from .provider import IpWhoIsProvider, ProviderError
from .validation import normalize_public_ip

FIELDS = ["ip_address", "country_code", "region_code", "asn", "isp", "organization", "country", "region", "city", "domain", "error", "cached"]


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="ipintel",
        description="Enrich public IPv4/IPv6 addresses with geolocation and ASN intelligence.",
    )
    parser.add_argument("ips", nargs="*", help="IP addresses; use '-' to read from stdin")
    parser.add_argument("-f", "--file", help="Read IP addresses from a text file")
    parser.add_argument("--format", choices=("table", "csv", "json"), default="table")
    parser.add_argument("--no-cache", action="store_true", help="Do not read or write local cache")
    parser.add_argument("--cache-ttl", type=int, default=86400, help="Cache lifetime in seconds (default: 86400)")
    parser.add_argument("--timeout", type=float, default=8.0, help="Provider request timeout in seconds")
    return parser


def read_inputs(args: argparse.Namespace) -> list[str]:
    values = list(args.ips)
    if args.file:
        with open(args.file, encoding="utf-8") as handle:
            values.extend(handle.readlines())
    if "-" in values:
        values = [value for value in values if value != "-"]
        values.extend(sys.stdin.readlines())
    cleaned: list[str] = []
    seen: set[str] = set()
    for line in values:
        for token in line.replace(",", " ").split():
            if token not in seen:
                seen.add(token)
                cleaned.append(token)
    return cleaned


def enrich(ips: Iterable[str], provider: IpWhoIsProvider, cache: ResultCache | None) -> list[IPRecord]:
    results: list[IPRecord] = []
    for raw_ip in ips:
        try:
            ip, version = normalize_public_ip(raw_ip)
        except ValueError as exc:
            results.append(IPRecord(ip_address=raw_ip, ip_version=0, error=str(exc)))
            continue

        cached = cache.get(ip) if cache else None
        if cached is not None:
            results.append(cached)
            continue
        try:
            record = provider.lookup(ip)
            record.ip_version = version
            if cache:
                cache.put(record)
            results.append(record)
        except ProviderError as exc:
            results.append(IPRecord(ip_address=ip, ip_version=version, error=str(exc)))
    return results


def render_table(records: list[IPRecord]) -> str:
    headers = ["IP Address", "Country", "Region", "ASN", "ISP / Organization"]
    rows = []
    for record in records:
        rows.append([
            record.ip_address,
            record.country_code,
            record.region_code,
            record.asn,
            record.isp or record.organization or (f"ERROR: {record.error}" if record.error else ""),
        ])
    widths = [max(len(headers[i]), *(len(row[i]) for row in rows)) for i in range(len(headers))]
    lines = ["  ".join(headers[i].ljust(widths[i]) for i in range(len(headers)))]
    lines.append("  ".join("-" * width for width in widths))
    lines.extend("  ".join(row[i].ljust(widths[i]) for i in range(len(headers))) for row in rows)
    return "\n".join(lines)


def render_csv(records: list[IPRecord]) -> str:
    import io
    output = io.StringIO()
    writer = csv.DictWriter(output, fieldnames=FIELDS, extrasaction="ignore")
    writer.writeheader()
    for record in records:
        writer.writerow(record.to_dict())
    return output.getvalue().rstrip()


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    if args.cache_ttl < 0:
        parser.error("--cache-ttl must be zero or greater")
    if args.timeout <= 0:
        parser.error("--timeout must be greater than zero")
    try:
        ips = read_inputs(args)
    except OSError as exc:
        parser.error(str(exc))
    if not ips:
        parser.error("provide at least one IP, --file, or '-' for stdin")

    cache = None if args.no_cache else ResultCache(ttl=args.cache_ttl)
    records = enrich(ips, IpWhoIsProvider(timeout=args.timeout), cache)
    if args.format == "json":
        print(json.dumps([record.to_dict() for record in records], indent=2))
    elif args.format == "csv":
        print(render_csv(records))
    else:
        print(render_table(records))
    return 1 if any(record.error for record in records) else 0


if __name__ == "__main__":
    raise SystemExit(main())
