"""Inbound calls: a card bill query, a lost card, a mobile banking lock-out and an insurance claim status."""

from __future__ import annotations

from ..cast import Cast
from ..defects import Flags
from ..pii import (
    fictional_account,
    fictional_card,
    fictional_contract,
    fictional_nik,
    fictional_otp,
    fictional_phone,
    read_aloud,
    spoken_digits,
)
from ..script import Mark, Script
from .common import A, C, customer_verdict, disclose, empathy, resolution, verification_prompt


def _read_number(s: Script, c: Cast, f: Flags, lead: str, digits: str) -> None:
    """The customer reads a number, in one breath or, when ``split_number`` is drawn, in two."""
    if f.split_number and len(digits) >= 12:
        half = len(digits) // 2
        s.say(C, f"{lead} {spoken_digits(digits[:half], c.rng)}")
        s.say(C, spoken_digits(digits[half:], c.rng), gap=1.1)
        return
    s.say(C, f"{lead} {read_aloud(digits, c.rng)}.")


def card_billing(s: Script, c: Cast, f: Flags) -> None:
    s.say(
        C,
        f"Iya {c.agent_address}, saya mau tanya soal tagihan kartu kredit saya bulan ini, "
        "kok jauh lebih besar dari biasanya?",
    )
    disclose(s, c, f)
    s.say(A, f"Dengan {c.honorific} siapa saya berbicara?")
    s.say(C, f"Dengan {c.customer}.")
    if not f.no_verification:
        s.say(A, verification_prompt(c, f, "nomor kartu kreditnya"), marks=(Mark.VERIFICATION,))
        _read_number(s, c, f, "Nomor kartunya", fictional_card(c.rng))
        s.say(A, f"Terima kasih {c.addressed}, datanya sudah sesuai.")
    s.say(A, "Mohon ditunggu sebentar, saya cek dulu transaksinya ya.", hold=True)
    s.say(
        A,
        f"Terima kasih sudah menunggu, {c.short}. Ada transaksi belanja online sebesar Rp 1.250.000 "
        f"tanggal tiga Oktober. Apakah {c.honorific} merasa melakukan transaksi tersebut?",
    )
    s.say(
        C,
        f"Wah, saya tidak pernah transaksi itu, {c.agent_address}. "
        "Saya kaget dan kecewa, kok bisa ada tagihan seperti ini?",
    )
    s.say(A, empathy(c, f))
    s.say(A, f"Untuk keamanan, kartu {c.honorific} kami blokir sementara dan transaksinya kami ajukan sanggahan.")
    s.say(C, "Terus prosesnya berapa lama? Saya tidak mau bayar transaksi yang bukan saya.")
    resolved = (
        "Sanggahan akan kami proses maksimal empat belas hari kerja, "
        f"dan nomor tiketnya sudah kami kirim lewat SMS, {c.short}."
    )
    s.say(A, resolution(c, f, resolved))
    s.say(C, customer_verdict(c, f))


def card_block(s: Script, c: Cast, f: Flags) -> None:
    s.say(C, f"{c.agent_address}, tolong, kartu debit saya hilang, dompet saya kecopetan di pasar tadi. Saya panik.")
    s.say(A, empathy(c, f))
    disclose(s, c, f)
    if not f.no_verification:
        s.say(A, verification_prompt(c, f, "NIK sesuai KTP"), marks=(Mark.VERIFICATION,))
        _read_number(s, c, f, "NIK saya", fictional_nik(c.rng, c.female_customer))
        s.say(A, "Dan nomor HP yang terdaftar?")
        s.say(C, f"Nomor HP saya {read_aloud(fictional_phone(c.rng), c.rng)}.")
    s.say(A, "Terima kasih, data sudah sesuai. Mohon ditunggu sebentar, saya proses pemblokirannya.", hold=True)
    s.say(A, f"Terima kasih sudah menunggu, {c.short}.")
    resolved = (
        f"Kartu debit {c.honorific} sudah kami blokir permanen per hari ini, dan kartu pengganti bisa diambil "
        "di kantor cabang terdekat dalam tiga hari kerja dengan membawa KTP."
    )
    s.say(A, resolution(c, f, resolved))
    s.say(C, f"Terus uang di rekening saya aman kan, {c.agent_address}?")
    s.say(A, f"Saldo di rekening {c.honorific} tetap aman, {c.short}.")
    s.say(C, customer_verdict(c, f))


def mobile_banking(s: Script, c: Cast, f: Flags) -> None:
    s.say(
        C,
        f"{c.agent_address}, saya tidak bisa masuk aplikasi mobile banking, katanya kode OTP salah terus. "
        "Sudah tiga kali coba, kesal saya.",
    )
    s.say(A, empathy(c, f))
    disclose(s, c, f)
    if not f.no_verification:
        s.say(A, verification_prompt(c, f, "nomor rekening yang terdaftar"), marks=(Mark.VERIFICATION,))
        _read_number(s, c, f, "Nomor rekening saya", fictional_account(c.rng))
    if f.otp_request:
        who = c.honorific
        s.say(A, f"Baik, supaya saya cek dari sistem, boleh {who} sebutkan kode OTP yang masuk ke HP {who}?")
        s.say(C, f"Oh, sebentar ya. Kodenya {spoken_digits(fictional_otp(c.rng), c.rng)}.")
    else:
        s.say(A, f"Terima kasih. Mohon jangan sebutkan kode OTP kepada siapa pun, termasuk petugas kami, {c.short}.")
        s.say(C, "Oh begitu, baik.")
    s.say(A, "Saya cek dulu status aksesnya, mohon ditunggu.", hold=True)
    s.say(A, f"Akses {c.honorific} terkunci karena salah memasukkan kode tiga kali.")
    s.say(A, resolution(c, f, f"Akses sudah kami reset, silakan login ulang dalam lima menit, {c.short}."))
    s.say(C, "Oke, saya coba sekarang ya.")
    s.say(C, customer_verdict(c, f), gap=4.0)


def claim_status(s: Script, c: Cast, f: Flags) -> None:
    s.say(
        C,
        f"Saya mau menanyakan klaim rawat inap saya, {c.agent_address}. "
        "Sudah dua minggu tidak ada kabar, saya khawatir.",
    )
    s.say(A, empathy(c, f))
    disclose(s, c, f)
    if not f.no_verification:
        s.say(A, verification_prompt(c, f, "nomor polis"), marks=(Mark.VERIFICATION,))
        _read_number(s, c, f, "Nomor polisnya", fictional_contract(c.rng))
    s.say(A, "Mohon ditunggu sebentar, saya cek status klaimnya.", hold=True)
    s.say(A, f"Klaim {c.honorific} saat ini masih dalam tahap verifikasi dokumen medis.")
    s.say(C, "Kenapa lama sekali? Dokumennya sudah saya kirim lengkap semua.")
    resolved = (
        f"Klaim {c.honorific} sudah kami eskalasi ke tim klaim, estimasi selesai maksimal tujuh hari kerja, "
        "dan notifikasinya akan kami kirim lewat SMS."
    )
    s.say(A, resolution(c, f, resolved))
    s.say(C, customer_verdict(c, f))
