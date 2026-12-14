# zatca-qr-helper

A small, dependency-free Python library that builds and decodes the QR payload used on Saudi ZATCA e-invoices.

## The problem

Every ZATCA e-invoice carries a QR code. The code is not a link. It is a Base64 string made of TLV (tag-length-value) fields: seller name, VAT number, timestamp, invoice total and VAT total. Phase 2 adds four more binary fields (invoice hash, signature, public key, certificate signature). Getting a byte wrong, or using character count instead of byte count for Arabic names, makes the QR fail validation.

## How it works

Each field is encoded as `1 byte tag + 1 byte length + value bytes`. The fields are joined and Base64-encoded.

| Tag | Field |
|-----|-------|
| 1 | Seller name |
| 2 | VAT registration number (15 digits) |
| 3 | Timestamp (ISO 8601) |
| 4 | Invoice total including VAT |
| 5 | VAT total |
| 6-9 | Phase 2 only: invoice hash, signature, public key, certificate signature |

Lengths are counted in UTF-8 bytes, so Arabic names are handled correctly. A value over 255 bytes raises an error, because the length field is a single byte.

## Usage

```python
from zatca_qr import build_qr_payload, decode_qr_payload

payload = build_qr_payload(
    seller_name="Sample Trading Co.",
    vat_number="300000000000003",
    timestamp="2026-01-15T10:30:00Z",
    total_with_vat="115.00",
    vat_total="15.00",
)

fields = decode_qr_payload(payload)   # {1: b'Sample Trading Co.', ...}
