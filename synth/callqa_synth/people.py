"""Fictional contact-centre staff and the fictional brand they answer for.

Kenari is an invented financial group used only in this demo; every agent and customer name is fictional.
"""

from __future__ import annotations

from dataclasses import dataclass
from enum import StrEnum


class Team(StrEnum):
    CARDS = "Card services"
    INSURANCE = "Insurance care"
    TELESALES = "Telesales"
    COLLECTIONS = "Collections"


@dataclass(frozen=True, slots=True)
class Agent:
    agent_id: str
    name: str
    first_name: str
    team: Team
    female: bool


AGENTS = (
    Agent("agt-01", "Rina Kartika", "Rina", Team.CARDS, True),
    Agent("agt-02", "Dimas Prasetyo", "Dimas", Team.CARDS, False),
    Agent("agt-03", "Ayu Lestari", "Ayu", Team.CARDS, True),
    Agent("agt-04", "Fajar Nugroho", "Fajar", Team.INSURANCE, False),
    Agent("agt-05", "Wulan Sari", "Wulan", Team.INSURANCE, True),
    Agent("agt-06", "Siti Rahmawati", "Siti", Team.TELESALES, True),
    Agent("agt-07", "Bayu Saputra", "Bayu", Team.TELESALES, False),
    Agent("agt-08", "Hendra Gunawan", "Hendra", Team.TELESALES, False),
    Agent("agt-09", "Agus Setiawan", "Agus", Team.COLLECTIONS, False),
    Agent("agt-10", "Maya Anggraini", "Maya", Team.COLLECTIONS, True),
    Agent("agt-11", "Yoga Pratama", "Yoga", Team.COLLECTIONS, False),
    Agent("agt-12", "Indah Permata", "Indah", Team.CARDS, True),
)

CUSTOMER_MEN = ("Andi", "Budi", "Joko", "Rudi", "Teguh", "Wahyu", "Hasan", "Eko", "Arif", "Dedi")
CUSTOMER_WOMEN = ("Sari", "Dewi", "Lina", "Nur", "Ratna", "Yuni", "Fitri", "Tari", "Mega", "Rani")

BRAND = {
    "bank": "Bank Kenari",
    "care": "Kenari Care",
    "life": "Kenari Life",
    "finance": "Kenari Finance",
}
