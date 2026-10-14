"""Scenes every call shares: opening, recording disclosure, verification, empathy, resolution and closing.

Each helper writes the clean version or the flagged variant of its scene, and records the reference label a
strict but fair human analyst would give it.
"""

from __future__ import annotations

from callqa_shared.speech import Speaker

from ..cast import Cast
from ..defects import Flags
from ..script import Mark, Script

A, C = Speaker.AGENT, Speaker.CUSTOMER
OPENING_GAP_S = 0.6
OUTBOUND_GAP_S = 1.2


def open_inbound(s: Script, c: Cast, f: Flags) -> None:
    a, w = c.agent.first_name, c.waktu
    marks = () if f.no_introduction else (Mark.INTRODUCTION,)
    if f.late_greeting:
        s.say(A, "Halo? Halo, suaranya putus-putus ya.", gap=2.5)
        s.say(C, f"Halo {c.agent_address}? Bisa dengar saya? Halo?")
        s.say(A, "Iya, sekarang sudah terdengar lebih jelas, silakan.")
        s.say(C, "Oke, oke. Sinyal di sini memang kurang bagus, maaf ya.")
        intro = "" if f.no_introduction else f", dengan saya {a} dari {c.brand}"
        s.say(A, f"Tidak apa-apa. Baik, selamat {w}{intro}, ada yang bisa saya bantu?", marks=(Mark.GREETING, *marks))
    elif f.no_greeting:
        intro = "" if f.no_introduction else f" dengan {a},"
        s.say(A, f"{c.brand},{intro} ada yang bisa dibantu?", gap=OPENING_GAP_S, marks=marks)
    elif f.informal_greeting:
        intro = "" if f.no_introduction else f" dengan {a},"
        greeting = f"{w.capitalize()}, {c.brand}{intro} ada yang bisa dibantu?"
        s.say(A, greeting, gap=OPENING_GAP_S, marks=(Mark.GREETING, *marks))
    else:
        intro = "" if f.no_introduction else f", dengan saya {a}"
        greeting = f"Selamat {w}, terima kasih telah menghubungi {c.brand}{intro}, ada yang bisa saya bantu?"
        s.say(A, greeting, gap=OPENING_GAP_S, marks=(Mark.GREETING, *marks))
    s.label("greeting", not f.no_greeting)
    s.label("introduction", not f.no_introduction)


def open_outbound(s: Script, c: Cast, f: Flags) -> None:
    a, w = c.agent.first_name, c.waktu
    who = f"{c.honorific} {c.customer}"
    if f.late_greeting:
        s.say(A, "Halo? Halo? Apakah terdengar?", gap=2.5)
        s.say(C, "Halo? Ini siapa ya? Suaranya kecil sekali.")
        s.say(A, "Mohon maaf, sepertinya sinyalnya kurang bagus. Sekarang bagaimana, sudah jelas?")
        s.say(C, "Iya, sudah lumayan. Ada apa ya?")
        s.say(A, f"Baik, selamat {w}, apakah benar saya berbicara dengan {who}?", marks=(Mark.GREETING,))
    elif f.no_greeting:
        s.say(A, f"Halo, dengan {who}?", gap=OUTBOUND_GAP_S)
    elif f.informal_greeting:
        s.say(A, f"{w.capitalize()}, dengan {who}?", gap=OUTBOUND_GAP_S, marks=(Mark.GREETING,))
    else:
        s.say(A, f"Selamat {w}, apakah benar saya berbicara dengan {who}?", gap=OUTBOUND_GAP_S, marks=(Mark.GREETING,))
    s.say(C, "Iya, betul, saya sendiri. Ini dari mana ya?")
    if f.no_introduction:
        s.say(A, f"Ini dari {c.brand}, {c.short}.")
    else:
        s.say(A, f"Perkenalkan, saya {a} dari {c.brand}.", marks=(Mark.INTRODUCTION,))
    s.label("greeting", not f.no_greeting)
    s.label("introduction", not f.no_introduction)


def disclose(s: Script, c: Cast, f: Flags) -> None:
    if f.no_disclosure or f.disclosure_after_closing:
        s.label("recording-disclosure", False)
        return
    if f.paraphrased_disclosure:
        s.say(A, f"Sebelumnya, untuk diketahui pembicaraan kita kami rekam ya, {c.short}.")
    else:
        s.say(
            A,
            c.rng.choice(
                [
                    "Sebelumnya kami informasikan bahwa panggilan ini direkam untuk peningkatan kualitas layanan.",
                    "Sebagai informasi, percakapan ini direkam untuk menjaga kualitas layanan kami.",
                ]
            ),
        )
    s.label("recording-disclosure", True)


def verification_prompt(c: Cast, f: Flags, what: str) -> str:
    if f.paraphrased_verification:
        return f"Boleh saya cocokkan dulu, {what} {c.honorific} berapa?"
    return f"Baik, untuk verifikasi data, boleh disebutkan {what}?"


def empathy(c: Cast, f: Flags) -> str:
    if f.no_empathy:
        return f"Untuk hal tersebut {c.honorific} perlu mengikuti prosedur yang berlaku."
    if f.paraphrased_empathy:
        return c.rng.choice(
            [
                f"Wah, pasti bikin panik ya {c.short}, tenang dulu, kita urus sama-sama.",
                f"Aduh, repot sekali ya {c.short}, sabar dulu, saya bantu sekarang.",
            ]
        )
    return c.rng.choice(
        [
            f"Mohon maaf atas ketidaknyamanannya, {c.short}. Saya mengerti ini membuat khawatir.",
            f"Saya paham kekhawatiran {c.honorific}, mohon maaf atas kendalanya.",
            f"Kami memahami situasi {c.honorific}, mohon maaf atas ketidaknyamanannya.",
        ]
    )


def resolution(c: Cast, f: Flags, resolved: str) -> str:
    if f.no_resolution:
        return c.rng.choice(
            [
                f"Nanti akan ada informasi lebih lanjut dari tim terkait ya, {c.short}.",
                f"Untuk itu silakan ditunggu saja kabarnya, {c.short}.",
            ]
        )
    return resolved


def customer_verdict(c: Cast, f: Flags) -> str:
    if f.unhappy_end:
        return c.rng.choice(
            [
                "Ya sudahlah. Saya kecewa, prosesnya lama dan ribet.",
                "Percuma juga ya. Saya sudah capek, kecewa sekali.",
                "Hmm, saya masih kesal, penjelasannya tidak jelas.",
                "Ya sudah, terima kasih.",
            ]
        )
    return c.rng.choice(
        [
            "Oke, jadi jelas sekarang. Terima kasih banyak ya, sangat membantu.",
            f"Syukurlah, lega rasanya. Terima kasih ya, {c.agent_address}.",
            "Baik, sudah beres kalau begitu. Terima kasih banyak.",
        ]
    )


def close_call(s: Script, c: Cast, f: Flags, inbound: bool) -> None:
    s.say(A, f"Ada lagi yang bisa saya bantu, {c.short}?")
    s.say(C, c.rng.choice(["Sudah, itu saja.", "Tidak ada, cukup.", "Itu saja dulu."]))
    if f.no_closing:
        s.say(A, f"Baik {c.short}, kalau begitu sampai di sini dulu.")
    elif inbound:
        s.say(
            A, f"Terima kasih telah menghubungi {c.brand}, {c.addressed}. Selamat beraktivitas.", marks=(Mark.CLOSING,)
        )
    else:
        s.say(A, f"Terima kasih atas waktunya, {c.addressed}. Selamat {c.waktu}.", marks=(Mark.CLOSING,))
    if f.disclosure_after_closing:
        s.say(A, f"Oh iya, satu lagi, panggilan ini direkam ya, {c.short}.")
    s.say(C, c.rng.choice(["Iya, sama-sama.", "Oke, sama-sama.", "Iya."]))
    s.label("closing", not f.no_closing)
