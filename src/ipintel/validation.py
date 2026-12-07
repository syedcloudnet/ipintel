"""IP address parsing and public-address validation."""

import ipaddress


def normalize_public_ip(value: str) -> tuple[str, int]:
    """Return canonical IP and version, rejecting non-global addresses."""
    try:
        address = ipaddress.ip_address(value.strip())
    except ValueError as exc:
        raise ValueError(f"Invalid IP address: {value!r}") from exc
    if not address.is_global:
        raise ValueError(f"{address} is not a globally routable public IP address")
    return str(address), address.version
