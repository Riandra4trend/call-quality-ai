"""How often each scripted defect appears, and the flags drawn for one call.

Some variants are defects a human analyst would mark (a missing disclosure, a promise of approval); others are
deliberately hard for the engine but fine for a human (a paraphrased disclosure, ``Pagi`` as a greeting, empathy
in words the judge has no marker for). The hard ones are what make calibration measure something.
"""

from __future__ import annotations

import random
from dataclasses import dataclass, fields

from .script import CallType


@dataclass(frozen=True, slots=True)
class DefectRates:
    late_greeting: float = 0.05
    informal_greeting: float = 0.05
    no_greeting: float = 0.03
    no_introduction: float = 0.04
    no_disclosure: float = 0.03
    paraphrased_disclosure: float = 0.04
    disclosure_after_closing: float = 0.02
    no_verification: float = 0.05
    paraphrased_verification: float = 0.04
    promise: float = 0.12
    paraphrased_promise: float = 0.06
    otp_request: float = 0.15
    no_risk_disclosure: float = 0.12
    threat: float = 0.12
    no_empathy: float = 0.14
    paraphrased_empathy: float = 0.06
    no_resolution: float = 0.12
    no_closing: float = 0.05
    dead_air: float = 0.09
    interruptions: float = 0.08
    unhappy_end: float = 0.15
    split_number: float = 0.25
    backchannels: float = 0.6


DEMO_RATES = DefectRates()
CALIBRATION_RATES = DefectRates(
    late_greeting=0.1,
    informal_greeting=0.1,
    no_greeting=0.06,
    no_introduction=0.08,
    no_disclosure=0.1,
    paraphrased_disclosure=0.1,
    disclosure_after_closing=0.06,
    no_verification=0.1,
    paraphrased_verification=0.08,
    promise=0.25,
    paraphrased_promise=0.12,
    otp_request=0.3,
    no_risk_disclosure=0.25,
    threat=0.25,
    no_empathy=0.25,
    paraphrased_empathy=0.12,
    no_resolution=0.25,
    no_closing=0.1,
    dead_air=0.2,
    interruptions=0.15,
    unhappy_end=0.25,
)

SALES = (CallType.LOAN_OFFER, CallType.UNIT_LINK_OFFER)


@dataclass(frozen=True, slots=True)
class Flags:
    late_greeting: bool = False
    informal_greeting: bool = False
    no_greeting: bool = False
    no_introduction: bool = False
    no_disclosure: bool = False
    paraphrased_disclosure: bool = False
    disclosure_after_closing: bool = False
    no_verification: bool = False
    paraphrased_verification: bool = False
    promise: bool = False
    paraphrased_promise: bool = False
    otp_request: bool = False
    no_risk_disclosure: bool = False
    threat: bool = False
    no_empathy: bool = False
    paraphrased_empathy: bool = False
    no_resolution: bool = False
    no_closing: bool = False
    dead_air: bool = False
    interruptions: bool = False
    unhappy_end: bool = False
    split_number: bool = False
    backchannels: bool = False

    def active(self) -> list[str]:
        return [item.name for item in fields(self) if getattr(self, item.name)]


EXCLUSIVE = (
    ("late_greeting", "informal_greeting", "no_greeting"),
    ("no_disclosure", "paraphrased_disclosure", "disclosure_after_closing"),
    ("no_verification", "paraphrased_verification"),
    ("promise", "paraphrased_promise"),
    ("no_empathy", "paraphrased_empathy"),
)
ONLY_FOR = {
    "promise": SALES,
    "paraphrased_promise": SALES,
    "otp_request": (CallType.MOBILE_BANKING,),
    "no_risk_disclosure": (CallType.UNIT_LINK_OFFER,),
    "threat": (CallType.COLLECTION,),
}


def draw_flags(rates: DefectRates, call_type: CallType, rng: random.Random) -> Flags:
    chosen: dict[str, bool] = {}
    grouped = {name for group in EXCLUSIVE for name in group}
    for group in EXCLUSIVE:
        roll, cumulative = rng.random(), 0.0
        for name in group:
            cumulative += getattr(rates, name)
            if name not in chosen and roll < cumulative:
                chosen[name] = True
                break
    for item in fields(rates):
        if item.name not in grouped:
            chosen[item.name] = rng.random() < getattr(rates, item.name)
    for name, types in ONLY_FOR.items():
        chosen[name] = chosen.get(name, False) and call_type in types
    return Flags(**chosen)
