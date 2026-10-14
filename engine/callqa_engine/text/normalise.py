"""Indonesian normalisation for matching: one canonical token stream with offsets back into the original line.

Contact-centre speech and its transcripts mix formal and informal forms (``tidak``, ``gak``, ``nggak``), joined and
split spellings (``terimakasih``) and fillers (``eh``, ``ehm``). Rubric phrases are matched against canonical
tokens, and every token keeps the character span it came from, so evidence can quote the original words.
"""

from __future__ import annotations

import re
import unicodedata
from dataclasses import dataclass

SLANG: dict[str, tuple[str, ...]] = {
    "gak": ("tidak",),
    "ga": ("tidak",),
    "gk": ("tidak",),
    "nggak": ("tidak",),
    "ngga": ("tidak",),
    "enggak": ("tidak",),
    "engga": ("tidak",),
    "tak": ("tidak",),
    "tdk": ("tidak",),
    "udah": ("sudah",),
    "udh": ("sudah",),
    "sdh": ("sudah",),
    "dah": ("sudah",),
    "blm": ("belum",),
    "aja": ("saja",),
    "gimana": ("bagaimana",),
    "makasih": ("terima", "kasih"),
    "makasi": ("terima", "kasih"),
    "terimakasih": ("terima", "kasih"),
    "trims": ("terima", "kasih"),
    "yg": ("yang",),
    "dgn": ("dengan",),
    "utk": ("untuk",),
    "krn": ("karena",),
    "sy": ("saya",),
    "bpk": ("bapak",),
    "pak": ("bapak",),
    "bu": ("ibu",),
    "jgn": ("jangan",),
    "bs": ("bisa",),
    "tlg": ("tolong",),
    "slamat": ("selamat",),
    "nomer": ("nomor",),
    "no": ("nomor",),
    "ok": ("oke",),
    "okay": ("oke",),
    "okey": ("oke",),
    "iyaa": ("iya",),
    "yaa": ("ya",),
    "telpon": ("telepon",),
    "tlp": ("telepon",),
}
FILLERS = frozenset({"eh", "ehm", "em", "emm", "hmm", "hm", "mm", "mmm", "ee", "eee", "anu", "umm"})
CLITICS = frozenset({"nya", "lah", "kah", "pun"})
NEGATORS = frozenset({"tidak", "bukan", "belum", "jangan"})
PLACEHOLDER_PREFIX = "#"
_TOKEN = re.compile(r"\[[A-Z]+\]|[^\W_]+(?:-[^\W_]+)*")


@dataclass(frozen=True, slots=True)
class Token:
    text: str
    start: int
    end: int


def fold(text: str) -> str:
    return unicodedata.normalize("NFKC", text).lower()


def canonical_word(word: str) -> tuple[str, ...]:
    """Canonical tokens for one written word: slang mapped, fillers dropped, ``ktp-nya`` joined to ``ktpnya``."""
    word = fold(word)
    if word in FILLERS:
        return ()
    if "-" in word:
        parts = word.split("-")
        if len(set(parts)) == 1:
            return (word,)
        if parts[-1] in CLITICS:
            return canonical_word("".join(parts))
        return tuple(token for part in parts for token in canonical_word(part))
    return SLANG.get(word, (word,))


def tokenize(text: str) -> list[Token]:
    tokens: list[Token] = []
    for match in _TOKEN.finditer(text):
        raw = match.group(0)
        if raw.startswith("["):
            tokens.append(Token(PLACEHOLDER_PREFIX + raw[1:-1].lower(), match.start(), match.end()))
            continue
        tokens.extend(Token(word, match.start(), match.end()) for word in canonical_word(raw))
    return tokens


def canonical_text(text: str) -> str:
    return " ".join(token.text for token in tokenize(text))
