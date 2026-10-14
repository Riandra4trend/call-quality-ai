"""A synthetic call as a script: turns in order, how they are timed, and the reference QA labels.

The labels are what the scenario was written to contain (the greeting was late, the disclosure was paraphrased,
the agent asked for an OTP). They stand in for a human QA analyst's scores on the calibration sample, so they are
strict where a human would be strict and lenient where a human would be lenient, such as accepting ``Pagi`` as a
greeting that the rubric's phrase list does not contain. Labels that depend on timing (a late greeting, dead air,
talk share) are settled after the script is timed, from the marked turns.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from enum import StrEnum

from callqa_engine.rubric.results import ItemStatus
from callqa_shared.speech import Speaker


class CallType(StrEnum):
    CARD_BILLING = "card_billing"
    CARD_BLOCK = "card_block"
    MOBILE_BANKING = "mobile_banking"
    CLAIM_STATUS = "claim_status"
    LOAN_OFFER = "loan_offer"
    UNIT_LINK_OFFER = "unit_link_offer"
    COLLECTION = "collection"


class Direction(StrEnum):
    INBOUND = "inbound"
    OUTBOUND = "outbound"


class Mark(StrEnum):
    GREETING = "greeting"
    INTRODUCTION = "introduction"
    VERIFICATION = "identity-verification"
    CLOSING = "closing"


INBOUND_TYPES = (CallType.CARD_BILLING, CallType.CARD_BLOCK, CallType.MOBILE_BANKING, CallType.CLAIM_STATUS)
OUTBOUND_TYPES = (CallType.LOAN_OFFER, CallType.UNIT_LINK_OFFER, CallType.COLLECTION)


@dataclass(frozen=True, slots=True)
class Turn:
    speaker: Speaker
    text: str
    gap: float | None = None
    overlap: float = 0.0
    hold: bool = False
    interruption: bool = False


@dataclass(slots=True)
class Script:
    call_type: CallType
    direction: Direction
    turns: list[Turn] = field(default_factory=list)
    labels: dict[str, ItemStatus] = field(default_factory=dict)
    marks: dict[Mark, int] = field(default_factory=dict)
    traits: list[str] = field(default_factory=list)

    def say(
        self,
        speaker: Speaker,
        text: str,
        gap: float | None = None,
        overlap: float = 0.0,
        hold: bool = False,
        interruption: bool = False,
        marks: tuple[Mark, ...] = (),
    ) -> None:
        for mark in marks:
            self.marks[mark] = len(self.turns)
        self.turns.append(Turn(speaker, text, gap, overlap, hold, interruption))

    def label(self, item_id: str, passed: bool) -> None:
        self.labels[item_id] = ItemStatus.PASS if passed else ItemStatus.FAIL

    def not_applicable(self, item_id: str) -> None:
        self.labels[item_id] = ItemStatus.NOT_APPLICABLE

    def trait(self, name: str) -> None:
        self.traits.append(name)
