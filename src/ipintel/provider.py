"""External IP intelligence provider adapter using only the standard library."""

import json
from urllib.error import HTTPError, URLError
from urllib.parse import urlencode
from urllib.request import Request, urlopen

from .models import IPRecord


class ProviderError(RuntimeError):
    """Raised when the enrichment provider cannot return a usable result."""


class IpWhoIsProvider:
    BASE_URL = "https://ipwho.is/"
    FIELDS = "success,message,ip,type,country,country_code,region,region_code,city,connection,"
    FIELDS += "timezone"

    def __init__(self, timeout: float = 8.0, user_agent: str = "IPINTEL/0.1.0") -> None:
        self.timeout = timeout
        self.user_agent = user_agent

    def lookup(self, ip: str) -> IPRecord:
        query = urlencode({"fields": self.FIELDS})
        request = Request(
            f"{self.BASE_URL}{ip}?{query}",
            headers={"User-Agent": self.user_agent, "Accept": "application/json"},
        )
        try:
            with urlopen(request, timeout=self.timeout) as response:
                payload = json.loads(response.read().decode("utf-8"))
        except HTTPError as exc:
            raise ProviderError(f"Provider returned HTTP {exc.code}") from exc
        except (URLError, TimeoutError, OSError) as exc:
            raise ProviderError(f"Could not reach enrichment provider: {exc}") from exc
        except (UnicodeDecodeError, json.JSONDecodeError) as exc:
            raise ProviderError("Provider returned an invalid JSON response") from exc

        if not isinstance(payload, dict) or not payload.get("success"):
            message = payload.get("message", "Lookup failed") if isinstance(payload, dict) else "Invalid response"
            raise ProviderError(str(message))

        connection = payload.get("connection") or {}
        return IPRecord(
            ip_address=str(payload.get("ip") or ip),
            ip_version=4 if payload.get("type") == "IPv4" else 6,
            country=str(payload.get("country") or ""),
            country_code=str(payload.get("country_code") or ""),
            region=str(payload.get("region") or ""),
            region_code=str(payload.get("region_code") or ""),
            city=str(payload.get("city") or ""),
            asn=(f"AS{connection['asn']}" if connection.get("asn") is not None else ""),
            isp=str(connection.get("isp") or ""),
            organization=str(connection.get("org") or ""),
            domain=str(connection.get("domain") or ""),
        )
