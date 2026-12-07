"""Small SQLite cache for successful enrichment results."""

import json
import sqlite3
import time
from pathlib import Path

from .models import IPRecord


class ResultCache:
    def __init__(self, path: str | None = None, ttl: int = 86400) -> None:
        default_path = Path.home() / ".cache" / "ipintel" / "cache.sqlite3"
        self.path = Path(path).expanduser() if path else default_path
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self.ttl = ttl
        with self._connect() as connection:
            connection.execute(
                "CREATE TABLE IF NOT EXISTS results (ip TEXT PRIMARY KEY, fetched_at REAL NOT NULL, payload TEXT NOT NULL)"
            )

    def _connect(self) -> sqlite3.Connection:
        return sqlite3.connect(self.path)

    def get(self, ip: str) -> IPRecord | None:
        with self._connect() as connection:
            row = connection.execute(
                "SELECT fetched_at, payload FROM results WHERE ip = ?", (ip,)
            ).fetchone()
        if row is None:
            return None
        fetched_at, payload = row
        if time.time() - fetched_at > self.ttl:
            self.delete(ip)
            return None
        data = json.loads(payload)
        data["cached"] = True
        return IPRecord(**data)

    def put(self, record: IPRecord) -> None:
        data = record.to_dict()
        data["cached"] = False
        with self._connect() as connection:
            connection.execute(
                "INSERT OR REPLACE INTO results (ip, fetched_at, payload) VALUES (?, ?, ?)",
                (record.ip_address, time.time(), json.dumps(data)),
            )

    def delete(self, ip: str) -> None:
        with self._connect() as connection:
            connection.execute("DELETE FROM results WHERE ip = ?", (ip,))
