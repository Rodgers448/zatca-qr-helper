"""TLV (tag-length-value) encoding used in ZATCA e-invoice QR codes.

Each field is: 1 byte tag, 1 byte length, then the value bytes.
The concatenated bytes are Base64-encoded to give the QR payload.

Tags 1-5 are the basic fields (Phase 1 and Phase 2 simplified invoices).
Tags 6-9 are added by Phase 2 (invoice hash, signature, public key,
certificate signature) and are binary/Base64 values supplied by the caller.
"""
from __future__ import annotations

import base64
from decimal import Decimal, InvalidOperation
from typing import Dict, Optional

TAG_SELLER_NAME = 1
TAG_VAT_NUMBER = 2
TAG_TIMESTAMP = 3
TAG_TOTAL_WITH_VAT = 4
TAG_VAT_TOTAL = 5
TAG_INVOICE_HASH = 6
TAG_SIGNATURE = 7
TAG_PUBLIC_KEY = 8
TAG_CERT_SIGNATURE = 9


class InvoiceQRError(ValueError):
    """Raised when invoice data cannot be encoded or a payload cannot be decoded."""


def _tlv(tag: int, value: bytes) -> bytes:
    if len(value) > 255:
        raise InvoiceQRError(f"Tag {tag} value is {len(value)} bytes; max is 255 with a 1-byte length")
    return bytes([tag, len(value)]) + value


def _money(value) -> str:
    try:
        return f"{Decimal(str(value)):.2f}"
    except InvalidOperation as exc:
        raise InvoiceQRError(f"Not a valid amount: {value!r}") from exc


def build_qr_payload(
    seller_name: str,
    vat_number: str,
    timestamp: str,
    total_with_vat,
    vat_total,
    invoice_hash: Optional[bytes] = None,
    signature: Optional[bytes] = None,
    public_key: Optional[bytes] = None,
    cert_signature: Optional[bytes] = None,
) -> str:
    """Return the Base64 QR payload for an invoice.

    timestamp: ISO 8601, e.g. "2022-04-25T15:30:00Z".
    Optional bytes arguments (tags 6-9) are only used for Phase 2.
    """
    if not seller_name.strip():
        raise InvoiceQRError("Seller name is required")
    if not (vat_number.isdigit() and len(vat_number) == 15):
        raise InvoiceQRError("VAT number should be 15 digits")
    if "T" not in timestamp:
        raise InvoiceQRError("Timestamp should be ISO 8601, e.g. 2022-04-25T15:30:00Z")

    out = b"".join(
        [
            _tlv(TAG_SELLER_NAME, seller_name.encode("utf-8")),
            _tlv(TAG_VAT_NUMBER, vat_number.encode("utf-8")),
            _tlv(TAG_TIMESTAMP, timestamp.encode("utf-8")),
            _tlv(TAG_TOTAL_WITH_VAT, _money(total_with_vat).encode("utf-8")),
            _tlv(TAG_VAT_TOTAL, _money(vat_total).encode("utf-8")),
        ]
    )
    for tag, value in (
        (TAG_INVOICE_HASH, invoice_hash),
        (TAG_SIGNATURE, signature),
        (TAG_PUBLIC_KEY, public_key),
        (TAG_CERT_SIGNATURE, cert_signature),
    ):
        if value is not None:
            out += _tlv(tag, value)
    return base64.b64encode(out).decode("ascii")


def decode_qr_payload(payload: str) -> Dict[int, bytes]:
    """Decode a Base64 QR payload into {tag: raw value bytes}."""
    try:
        data = base64.b64decode(payload, validate=True)
    except Exception as exc:
        raise InvoiceQRError("Payload is not valid Base64") from exc
    fields: Dict[int, bytes] = {}
    i = 0
    while i < len(data):
        if i + 2 > len(data):
            raise InvoiceQRError("Truncated TLV header")
        tag, length = data[i], data[i + 1]
        i += 2
        if i + length > len(data):
            raise InvoiceQRError(f"Tag {tag} runs past the end of the payload")
        fields[tag] = data[i : i + length]
        i += length
    return fields
