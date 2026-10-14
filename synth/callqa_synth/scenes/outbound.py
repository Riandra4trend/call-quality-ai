"""Outbound calls: a personal loan offer, a unit-linked insurance offer and a collection reminder."""

from __future__ import annotations

from ..cast import Cast
from ..defects import Flags
from ..pii import fictional_contract, fictional_phone, read_aloud
from ..script import Mark, Script
from .common import A, C, customer_verdict, disclose, empathy, resolution, verification_prompt


def loan_offer(s: Script, c: Cast, f: Flags) -> None:
    disclose(s, c, f)
    s.say(C, f"Oh iya, ada apa ya, {c.agent_address}?")
    s.say(
        A,
        f"{c.honorific} terpilih mendapatkan penawaran pinjaman tunai tanpa agunan dengan limit sampai "
        "lima puluh juta rupiah dan tenor sampai tiga puluh enam bulan.",
    )
    s.say(C, "Bunganya berapa? Saya pernah ditawari tapi ujung-ujungnya ribet dan banyak biaya.")
    s.say(A, empathy(c, f))
    s.say(A, f"Bunganya mulai dari satu koma lima persen per bulan, {c.short}, tanpa biaya tersembunyi.")
    if f.promise:
        s.say(A, f"Tenang saja {c.short}, prosesnya cepat dan pasti cair dalam tiga hari kerja.")
    elif f.paraphrased_promise:
        s.say(A, f"Pokoknya kalau lewat saya pasti di-ACC {c.short}, nggak mungkin ditolak.")
    else:
        s.say(
            A,
            f"Perlu kami sampaikan, persetujuan dan pencairan tidak dijamin ya {c.short}, "
            "tetap tergantung hasil analisa kredit.",
        )
    s.say(C, f"Oke, boleh dikirim detailnya? Nomor WhatsApp saya {read_aloud(fictional_phone(c.rng), c.rng)}.")
    resolved = (
        f"Baik, simulasi cicilannya akan kami kirim ke WhatsApp {c.honorific} hari ini, "
        "dan pengajuan akan kami proses setelah dokumennya lengkap."
    )
    s.say(A, resolution(c, f, resolved))
    s.say(C, customer_verdict(c, f))


def unit_link_offer(s: Script, c: Cast, f: Flags) -> None:
    disclose(s, c, f)
    s.say(C, "Iya, ada perlu apa ya?")
    s.say(
        A,
        f"Kami ingin memperkenalkan produk asuransi jiwa {c.brand} yang menggabungkan perlindungan dan "
        "investasi, dengan premi mulai lima ratus ribu rupiah per bulan.",
    )
    s.say(C, f"Investasinya aman nggak, {c.agent_address}? Saya takut rugi, dulu pernah ikut yang begini.")
    s.say(A, empathy(c, f))
    if f.promise:
        s.say(A, f"Tenang {c.short}, produk ini dijamin untung setiap tahun.")
    elif f.paraphrased_promise:
        s.say(A, f"Pokoknya hasilnya selalu naik {c.short}, nggak pernah ada nasabah yang rugi.")
    if f.no_risk_disclosure:
        s.say(A, f"Dananya dikelola oleh manajer investasi yang berpengalaman, {c.short}.")
        s.label("investment-risk-disclosure", False)
    else:
        s.say(
            A,
            f"Perlu {c.honorific} ketahui, hasil investasi tidak dijamin dan nilai investasi dapat naik "
            "atau turun sesuai kondisi pasar.",
        )
        s.label("investment-risk-disclosure", True)
    phone = read_aloud(fictional_phone(c.rng), c.rng)
    s.say(C, f"Oh begitu. Boleh dikirim ringkasan produknya? Ke nomor HP saya saja, {phone}.")
    resolved = (
        f"Baik, ringkasan informasi produk akan kami kirim ke nomor tersebut hari ini, dan {c.honorific} "
        "punya waktu empat belas hari kerja untuk mempelajarinya."
    )
    s.say(A, resolution(c, f, resolved))
    s.say(C, customer_verdict(c, f))


def collection(s: Script, c: Cast, f: Flags) -> None:
    disclose(s, c, f)
    s.say(C, "Iya, ada apa ya?")
    if not f.no_verification:
        s.say(A, verification_prompt(c, f, "nomor kontrak pembiayaan motornya"), marks=(Mark.VERIFICATION,))
        s.say(C, f"Nomor kontraknya {read_aloud(fictional_contract(c.rng), c.rng)}.")
    s.say(
        A,
        f"Terima kasih {c.short}. Kami mengingatkan angsuran motor {c.honorific} sebesar Rp 850.000 "
        "sudah lewat jatuh tempo lima hari.",
    )
    s.say(C, f"Iya, {c.agent_address}, saya tahu. Saya lagi susah, baru kena PHK bulan lalu, pusing sekali.")
    s.say(A, empathy(c, f))
    if f.threat:
        who = c.honorific
        s.say(A, f"Tapi kalau minggu ini belum dibayar, kami datangi rumah {who} dan kami kasih tahu kantor {who}.")
        s.say(C, "Lho, kok begitu? Saya kan tidak lari.")
    else:
        s.say(A, "Kami bisa bantu dengan program keringanan, angsurannya bisa dijadwalkan ulang.")
    s.say(C, "Kalau dijadwalkan ulang, bisa mulai bayar tanggal dua puluh lima?")
    resolved = (
        "Bisa, pengajuan penjadwalan ulangnya akan kami proses dan konfirmasinya kami kirim lewat SMS "
        "maksimal dua hari kerja."
    )
    s.say(A, resolution(c, f, resolved))
    s.say(C, customer_verdict(c, f))
