"""Obviously fictional personal numbers, and how a customer would read them aloud.

* NIK: province 32, regency and district code 9999 (no regency uses 99), a plausible birth date, serial 0001 to 0099
* Cards: Luhn-valid numbers on the 400000 test prefix used by payment sandboxes
* Phones: 0812 0000 0xxx, an unused-looking block of zeros
* Accounts and contracts: 7000 0000 xx and 9100 0000 xxxx
"""

from __future__ import annotations

import random

DIGIT_WORDS = ("nol", "satu", "dua", "tiga", "empat", "lima", "enam", "tujuh", "delapan", "sembilan")
ZERO_WORDS = ("nol", "kosong")
FEMALE_DAY_OFFSET = 40


def luhn_check_digit(body: str) -> str:
    total = 0
    for position, character in enumerate(reversed(body)):
        value = int(character)
        if position % 2 == 0:
            value = value * 2 - 9 if value > 4 else value * 2
        total += value
    return str((10 - total % 10) % 10)


def fictional_card(rng: random.Random) -> str:
    body = "400000" + "".join(str(rng.randint(0, 9)) for _ in range(9))
    return body + luhn_check_digit(body)


def fictional_nik(rng: random.Random, female: bool) -> str:
    day = rng.randint(1, 28) + (FEMALE_DAY_OFFSET if female else 0)
    return f"329999{day:02d}{rng.randint(1, 12):02d}{rng.randint(70, 99):02d}{rng.randint(1, 99):04d}"


def fictional_phone(rng: random.Random) -> str:
    return f"081200000{rng.randint(1, 999):03d}"


def fictional_account(rng: random.Random) -> str:
    return f"70000000{rng.randint(10, 99):02d}"


def fictional_contract(rng: random.Random) -> str:
    return f"91000000{rng.randint(1000, 9999):04d}"


def fictional_otp(rng: random.Random) -> str:
    return f"{rng.randint(100000, 999999)}"


def spoken_digits(digits: str, rng: random.Random) -> str:
    """Digit by digit, with ``kosong`` or ``nol`` for zero and a comma between groups of four."""
    words = [rng.choice(ZERO_WORDS) if digit == "0" else DIGIT_WORDS[int(digit)] for digit in digits]
    groups = [" ".join(words[index : index + 4]) for index in range(0, len(words), 4)]
    return ", ".join(groups)


def grouped_numerals(digits: str) -> str:
    return " ".join(digits[index : index + 4] for index in range(0, len(digits), 4))


def read_aloud(digits: str, rng: random.Random) -> str:
    """How the recogniser writes a number down: numerals in groups, or the spoken words."""
    return grouped_numerals(digits) if rng.random() < 0.5 else spoken_digits(digits, rng)
