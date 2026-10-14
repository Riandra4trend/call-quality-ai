"""Labelling a spoken digit run: national ID (NIK), card, phone, account, OTP, or an unlabelled long number.

Context decides first: the nearest keyword before the run, in the same line or the line before it (the agent's
question usually names what the customer is about to read). Structure decides when there is no keyword: the NIK
layout (province code, birth date with 40 added for women, serial), the Luhn checksum, the mobile prefix.

Checksums only label. A recogniser that mishears one digit of a card number breaks its Luhn checksum, and a NIK
and many card numbers are both 16 digits, so gating redaction on a checksum would leak exactly the numbers that
were nearly right. Every run of eight or more digits is redacted whatever its label.
"""

from __future__ import annotations

from collections.abc import Sequence
from enum import StrEnum

from ..transcript import PiiKind

NIK_LENGTH = 16
GENERIC_MIN_DIGITS = 8
OTP_DIGITS = range(4, 9)
CARD_DIGITS = range(12, 20)
LUHN_DIGITS = range(13, 20)
PHONE_DIGITS = range(8, 15)
ACCOUNT_MIN_DIGITS = 6
NIK_CONTEXT_DIGITS = range(12, 19)
FEMALE_DAY_OFFSET = 40
PROVINCE_CODES = frozenset(
    {11, 12, 13, 14, 15, 16, 17, 18, 19, 21, 31, 32, 33, 34, 35, 36, 51, 52, 53, 61, 62, 63, 64, 65}
    | {71, 72, 73, 74, 75, 76, 81, 82, 91, 92, 93, 94, 95, 96}
)


class Context(StrEnum):
    OTP = "otp"
    NIK = "nik"
    CARD = "card"
    PHONE = "phone"
    ACCOUNT = "account"


KEYWORDS: dict[str, Context] = {
    "otp": Context.OTP,
    "token": Context.OTP,
    "verifikasi": Context.OTP,
    "aktivasi": Context.OTP,
    "kode": Context.OTP,
    "kodenya": Context.OTP,
    "pin": Context.OTP,
    "nik": Context.NIK,
    "ktp": Context.NIK,
    "kependudukan": Context.NIK,
    "kartu": Context.CARD,
    "cc": Context.CARD,
    "telepon": Context.PHONE,
    "telpon": Context.PHONE,
    "hp": Context.PHONE,
    "handphone": Context.PHONE,
    "ponsel": Context.PHONE,
    "whatsapp": Context.PHONE,
    "wa": Context.PHONE,
    "rekening": Context.ACCOUNT,
    "norek": Context.ACCOUNT,
    "kontrak": Context.ACCOUNT,
    "polis": Context.ACCOUNT,
    "pinjaman": Context.ACCOUNT,
    "nasabah": Context.ACCOUNT,
    "pelanggan": Context.ACCOUNT,
    "va": Context.ACCOUNT,
    "virtual": Context.ACCOUNT,
}
TANDA_PENDUDUK = ("tanda", "penduduk")
NYA = "nya"


def luhn_valid(digits: str) -> bool:
    if not digits.isdigit() or len(digits) < 2:
        return False
    total = 0
    for position, character in enumerate(reversed(digits)):
        value = int(character)
        if position % 2 == 1:
            value = value * 2 - 9 if value > 4 else value * 2
        total += value
    return total % 10 == 0


def nik_structure_valid(digits: str) -> bool:
    if len(digits) != NIK_LENGTH or not digits.isdigit():
        return False
    province, day, month, serial = int(digits[:2]), int(digits[6:8]), int(digits[8:10]), int(digits[12:])
    day = day - FEMALE_DAY_OFFSET if day > FEMALE_DAY_OFFSET else day
    return province in PROVINCE_CODES and 1 <= day <= 31 and 1 <= month <= 12 and serial > 0


def is_mobile_number(digits: str) -> bool:
    local = digits.startswith("08") and 10 <= len(digits) <= 13
    international = digits.startswith("628") and 11 <= len(digits) <= 14
    return local or international


def nearest_context(words: Sequence[str]) -> Context | None:
    """The keyword closest before the run decides; ``kartu tanda penduduk`` is an ID card, not a payment card."""
    for index in range(len(words) - 1, -1, -1):
        context = KEYWORDS.get(words[index]) or KEYWORDS.get(words[index].removesuffix(NYA))
        if context is Context.CARD and tuple(words[index + 1 : index + 3]) == TANDA_PENDUDUK:
            return Context.NIK
        if context is not None:
            return context
    return None


def _by_context(digits: str, context: Context) -> PiiKind | None:
    count = len(digits)
    if context is Context.OTP and count in OTP_DIGITS:
        return PiiKind.OTP
    if context is Context.NIK and count in NIK_CONTEXT_DIGITS:
        return PiiKind.NIK
    if context is Context.CARD and count in CARD_DIGITS:
        return PiiKind.CARD
    if context is Context.PHONE and count in PHONE_DIGITS:
        return PiiKind.PHONE
    if context is Context.ACCOUNT and count >= ACCOUNT_MIN_DIGITS:
        return PiiKind.ACCOUNT
    return None


def _by_structure(digits: str) -> PiiKind | None:
    if is_mobile_number(digits):
        return PiiKind.PHONE
    if len(digits) in LUHN_DIGITS and luhn_valid(digits):
        return PiiKind.CARD
    if nik_structure_valid(digits):
        return PiiKind.NIK
    if len(digits) >= GENERIC_MIN_DIGITS:
        return PiiKind.NUMBER
    return None


def classify(digits: str, context: Context | None) -> tuple[PiiKind | None, bool | None]:
    """The label and, for a card, whether its Luhn checksum holds. ``None`` means the run is not redacted."""
    kind = _by_context(digits, context) if context is not None else None
    kind = kind or _by_structure(digits)
    checksum = luhn_valid(digits) if kind is PiiKind.CARD else None
    return kind, checksum
