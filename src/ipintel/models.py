"""Data model for normalized IP intelligence results."""

from dataclasses import asdict, dataclass


@dataclass
class IPRecord:
    ip_address: str
    ip_version: int
    country: str = ""
    country_code: str = ""
    region: str = ""
    region_code: str = ""
    city: str = ""
    asn: str = ""
    isp: str = ""
    organization: str = ""
    domain: str = ""
    error: str = ""
    cached: bool = False

    def to_dict(self) -> dict[str, object]:
        """Return a JSON-serializable representation."""
        return asdict(self)
