"""Who is on a synthetic call and how they address each other."""

from __future__ import annotations

import random
from dataclasses import dataclass

from .people import BRAND, CUSTOMER_MEN, CUSTOMER_WOMEN, Agent
from .script import CallType

MORNING_END_HOUR = 11
MIDDAY_END_HOUR = 15
AFTERNOON_END_HOUR = 18
INSURANCE_TYPES = (CallType.CLAIM_STATUS, CallType.UNIT_LINK_OFFER)
FINANCE_TYPES = (CallType.LOAN_OFFER, CallType.COLLECTION)


@dataclass(frozen=True, slots=True)
class Cast:
    agent: Agent
    customer: str
    female_customer: bool
    waktu: str
    brand: str
    rng: random.Random

    @property
    def honorific(self) -> str:
        return "Ibu" if self.female_customer else "Bapak"

    @property
    def short(self) -> str:
        return "Bu" if self.female_customer else "Pak"

    @property
    def agent_address(self) -> str:
        return "Mbak" if self.agent.female else "Mas"

    @property
    def addressed(self) -> str:
        return f"{self.short} {self.customer}"


def time_of_day(hour: int) -> str:
    if hour < MORNING_END_HOUR:
        return "pagi"
    if hour < MIDDAY_END_HOUR:
        return "siang"
    if hour < AFTERNOON_END_HOUR:
        return "sore"
    return "malam"


def brand_for(call_type: CallType) -> str:
    if call_type in INSURANCE_TYPES:
        return BRAND["life"]
    if call_type in FINANCE_TYPES:
        return BRAND["finance"]
    return BRAND["care"]


def make_cast(agent: Agent, call_type: CallType, hour: int, rng: random.Random) -> Cast:
    female = rng.random() < 0.5
    customer = rng.choice(CUSTOMER_WOMEN if female else CUSTOMER_MEN)
    return Cast(agent, customer, female, time_of_day(hour), brand_for(call_type), rng)
