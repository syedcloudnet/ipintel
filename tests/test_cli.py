import tempfile
import unittest
from pathlib import Path

from ipintel.cache import ResultCache
from ipintel.cli import enrich, render_csv, render_table
from ipintel.models import IPRecord


class FakeProvider:
    def lookup(self, ip):
        return IPRecord(ip_address=ip, ip_version=4, country_code="US", region_code="CA", asn="AS15169", isp="Google LLC")


class TestCliHelpers(unittest.TestCase):
    def test_enrich_uses_provider(self):
        records = enrich(["8.8.8.8"], FakeProvider(), None)
        self.assertEqual(records[0].asn, "AS15169")

    def test_invalid_ip_becomes_error_record(self):
        records = enrich(["bad-input"], FakeProvider(), None)
        self.assertTrue(records[0].error)

    def test_successful_result_is_cached(self):
        with tempfile.TemporaryDirectory() as directory:
            cache = ResultCache(str(Path(directory) / "cache.sqlite3"))
            first = enrich(["8.8.8.8"], FakeProvider(), cache)
            second = enrich(["8.8.8.8"], FakeProvider(), cache)
            self.assertFalse(first[0].cached)
            self.assertTrue(second[0].cached)

    def test_table_and_csv_render(self):
        records = [IPRecord(ip_address="8.8.8.8", ip_version=4, country_code="US", asn="AS15169", isp="Google LLC")]
        self.assertIn("Google LLC", render_table(records))
        self.assertIn("AS15169", render_csv(records))


if __name__ == "__main__":
    unittest.main()
