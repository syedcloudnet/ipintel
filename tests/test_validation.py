import unittest

from ipintel.validation import normalize_public_ip


class TestIPValidation(unittest.TestCase):
    def test_ipv4_is_normalized(self):
        self.assertEqual(normalize_public_ip(" 8.8.8.8 "), ("8.8.8.8", 4))

    def test_ipv6_is_supported(self):
        self.assertEqual(normalize_public_ip("2001:4860:4860::8888"), ("2001:4860:4860::8888", 6))

    def test_invalid_input_is_rejected(self):
        with self.assertRaises(ValueError):
            normalize_public_ip("not-an-ip")

    def test_private_ip_is_rejected(self):
        with self.assertRaises(ValueError):
            normalize_public_ip("192.168.1.10")

    def test_loopback_is_rejected(self):
        with self.assertRaises(ValueError):
            normalize_public_ip("127.0.0.1")


if __name__ == "__main__":
    unittest.main()
