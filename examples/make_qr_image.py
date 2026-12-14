"""Build a payload from sample data and save it as a QR image.

Needs: pip install qrcode[pil]
"""
import qrcode
from zatca_qr import build_qr_payload

payload = build_qr_payload(
    seller_name="Sample Trading Co.",
    vat_number="300000000000003",
    timestamp="2026-01-15T10:30:00Z",
    total_with_vat="115.00",
    vat_total="15.00",
)
print(payload)
qrcode.make(payload).save("sample_invoice_qr.png")
