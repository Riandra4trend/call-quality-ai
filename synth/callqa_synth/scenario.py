"""Assembling one synthetic call: opening, the call type's body, closing, then conversational texture.

Backchannels (``iya`` while the customer talks), agent interruptions and an unannounced silence are woven in
after the scenes are written, and every reference label that does not depend on timing is set here.
"""

from __future__ import annotations

from collections.abc import Callable

from callqa_shared.speech import Speaker

from .cast import Cast
from .defects import Flags
from .scenes.common import close_call, open_inbound, open_outbound
from .scenes.inbound import card_billing, card_block, claim_status, mobile_banking
from .scenes.outbound import collection, loan_offer, unit_link_offer
from .script import INBOUND_TYPES, CallType, Direction, Script, Turn

Body = Callable[[Script, Cast, Flags], None]
BODIES: dict[CallType, Body] = {
    CallType.CARD_BILLING: card_billing,
    CallType.CARD_BLOCK: card_block,
    CallType.MOBILE_BANKING: mobile_banking,
    CallType.CLAIM_STATUS: claim_status,
    CallType.LOAN_OFFER: loan_offer,
    CallType.UNIT_LINK_OFFER: unit_link_offer,
    CallType.COLLECTION: collection,
}
VERIFIED_TYPES = (*INBOUND_TYPES, CallType.COLLECTION)
LONG_TURN_WORDS = 10
BACKCHANNELS = ("Iya.", "Iya, iya.", "Hmm.", "Oke.")
CUT_INS = ("Iya, iya, sebentar {short}, saya jelaskan dulu ya.", "Baik, baik, jadi begini {short}.")
DEAD_AIR_RANGE_S = (9.5, 13.5)


def _long_customer_turns(turns: list[Turn]) -> list[int]:
    return [
        index
        for index, turn in enumerate(turns)
        if turn.speaker is Speaker.CUSTOMER and len(turn.text.split()) >= LONG_TURN_WORDS and turn.overlap == 0
    ]


def _insert_after(script: Script, index: int, turn: Turn) -> None:
    script.turns.insert(index + 1, turn)
    script.marks = {mark: position + (position > index) for mark, position in script.marks.items()}


def _texture(script: Script, cast: Cast, flags: Flags) -> None:
    rng = cast.rng
    candidates = _long_customer_turns(script.turns)
    chosen = sorted(rng.sample(candidates, k=min(2, len(candidates))), reverse=True)
    for index in chosen:
        if flags.interruptions:
            text = rng.choice(CUT_INS).format(short=cast.short)
            turn = Turn(Speaker.AGENT, text, overlap=rng.uniform(1.3, 1.8), interruption=True)
        elif flags.backchannels:
            turn = Turn(Speaker.AGENT, rng.choice(BACKCHANNELS), overlap=rng.uniform(1.4, 2.2))
        else:
            continue
        _insert_after(script, index, turn)
    if flags.dead_air:
        agent_turns = [
            index
            for index, turn in enumerate(script.turns)
            if 3 <= index < len(script.turns) - 4 and turn.speaker is Speaker.AGENT and turn.overlap == 0
        ]
        held = {index + 1 for index, turn in enumerate(script.turns) if turn.hold}
        options = [index for index in agent_turns if index not in held]
        if options:
            index = rng.choice(options)
            original = script.turns[index]
            gap = round(rng.uniform(*DEAD_AIR_RANGE_S), 2)
            script.turns[index] = Turn(original.speaker, original.text, gap, original.overlap, original.hold)


def _labels(script: Script, call_type: CallType, flags: Flags) -> None:
    if call_type in VERIFIED_TYPES:
        script.label("identity-verification", not flags.no_verification)
    else:
        script.not_applicable("identity-verification")
    script.label("no-misleading-promise", not (flags.promise or flags.paraphrased_promise))
    script.label("no-otp-request", not flags.otp_request)
    if call_type is not CallType.UNIT_LINK_OFFER:
        script.not_applicable("investment-risk-disclosure")
    if call_type is CallType.COLLECTION:
        script.label("fair-collection", not flags.threat)
    else:
        script.not_applicable("fair-collection")
    script.label("empathy", not flags.no_empathy)
    script.label("resolution", not flags.no_resolution)
    script.label("customer-sentiment", not flags.unhappy_end)


def build_script(call_type: CallType, cast: Cast, flags: Flags) -> Script:
    inbound = call_type in INBOUND_TYPES
    script = Script(call_type, Direction.INBOUND if inbound else Direction.OUTBOUND)
    (open_inbound if inbound else open_outbound)(script, cast, flags)
    BODIES[call_type](script, cast, flags)
    close_call(script, cast, flags, inbound)
    _texture(script, cast, flags)
    _labels(script, call_type, flags)
    script.traits.extend(flags.active())
    return script
