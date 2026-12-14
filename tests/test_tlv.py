import unittest
from zatca_qr import build_qr_payload, decode_qr_payload, InvoiceQRError


class TestTLV(unittest.TestCase):
    def test_known_vector(self):
        payload = build_qr_payload(
            "Bobs Records", "310122393500003", "2022-04-25T15:30:00Z", "1000.00", "150.00"
        )
        self.assertEqual(
            payload,
            "AQxCb2JzIFJlY29yZHMCDzMxMDEyMjM5MzUwMDAwMwMUMjAyMi0wNC0yNVQxNTozMDowMFoEBzEwMDAuMDAFBjE1MC4wMA==",
        )

    def test_round_trip_arabic_name(self):
        payload = build_qr_payload("شركة الاختبار", "300000000000003", "2026-01-15T10:30:00Z", 115, 15)
        fields = decode_qr_payload(payload)
        self.assertEqual(fields[1].decode("utf-8"), "شركة الاختبار")
        self.assertEqual(fields[4], b"115.00")
        self.assertEqual(fields[5], b"15.00")

    def test_phase2_tags(self):
        payload = build_qr_payload(
            "X", "300000000000003", "2026-01-15T10:30:00Z", 1, 0,
            invoice_hash=b"h" * 44, signature=b"s" * 70, public_key=b"k" * 88, cert_signature=b"c" * 70,
        )
        fields = decode_qr_payload(payload)
        self.assertEqual(set(fields), {1, 2, 3, 4, 5, 6, 7, 8, 9})

    def test_bad_vat(self):
        with self.assertRaises(InvoiceQRError):
            build_qr_payload("X", "123", "2026-01-15T10:30:00Z", 1, 0)

    def test_value_too_long(self):
        with self.assertRaises(InvoiceQRError):
            build_qr_payload("X" * 300, "300000000000003", "2026-01-15T10:30:00Z", 1, 0)

    def test_truncated_payload(self):
        with self.assertRaises(InvoiceQRError):
            decode_qr_payload("AQ==")


if __name__ == "__main__":
    unittest.main()
