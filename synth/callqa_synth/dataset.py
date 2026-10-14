"""A stream of synthetic calls: metadata, the timed script, rendered audio and reference labels.

Calls are generated one at a time so a large demo set never sits in memory. Most recordings are two-leg stereo
(some with headset bleed, some with the agent on the right channel, as a second recorder model would write them);
a few are the same mix written to both channels, and a few are true mono, so every ingest path is exercised.
"""

from __future__ import annotations

import random
from collections.abc import Iterator
from dataclasses import dataclass
from datetime import date, datetime, time, timedelta, timezone
from enum import StrEnum

import numpy as np

from callqa_engine.asr.fixture import FixtureTranscript
from callqa_engine.pipeline import CallMeta
from callqa_engine.rubric.results import ItemStatus
from callqa_engine.rubric.schema import Rubric
from callqa_ingest.audio import AudioClip
from callqa_ingest.channels import ChannelMap
from callqa_shared.speech import Speaker

from .cast import make_cast
from .defects import DefectRates, draw_flags
from .people import AGENTS, Agent, Team
from .scenario import build_script
from .script import CallType, Direction
from .timing import time_script, timed_labels
from .voice import RATE, finish, render_speaker, voice_for

WIB = timezone(timedelta(hours=7), "WIB")
WORKDAYS = (date(2026, 10, 7), date(2026, 10, 8), date(2026, 10, 9), date(2026, 10, 12), date(2026, 10, 13))
CALL_TYPE_WEIGHTS = {
    CallType.CARD_BILLING: 0.2,
    CallType.CARD_BLOCK: 0.1,
    CallType.MOBILE_BANKING: 0.16,
    CallType.CLAIM_STATUS: 0.12,
    CallType.LOAN_OFFER: 0.14,
    CallType.UNIT_LINK_OFFER: 0.1,
    CallType.COLLECTION: 0.18,
}
TEAM_FOR = {
    CallType.CARD_BILLING: Team.CARDS,
    CallType.CARD_BLOCK: Team.CARDS,
    CallType.MOBILE_BANKING: Team.CARDS,
    CallType.CLAIM_STATUS: Team.INSURANCE,
    CallType.LOAN_OFFER: Team.TELESALES,
    CallType.UNIT_LINK_OFFER: Team.TELESALES,
    CallType.COLLECTION: Team.COLLECTIONS,
}
PREFIX = {Direction.INBOUND: "INB", Direction.OUTBOUND: "OUT"}
AGENT_LEVEL_DBFS, CUSTOMER_LEVEL_DBFS = -20.0, -23.0
AGENT_NOISE_DBFS, CUSTOMER_NOISE_DBFS = -60.0, -55.0
BLEED_DB = -30.0


class Recording(StrEnum):
    STEREO = "stereo"
    STEREO_BLEED = "stereo_bleed"
    STEREO_AGENT_RIGHT = "stereo_agent_right"
    DUPLICATED = "duplicated"
    MONO = "mono"


RECORDING_WEIGHTS = {
    Recording.STEREO: 0.62,
    Recording.STEREO_BLEED: 0.19,
    Recording.STEREO_AGENT_RIGHT: 0.12,
    Recording.DUPLICATED: 0.04,
    Recording.MONO: 0.03,
}


@dataclass(frozen=True, slots=True)
class SyntheticCall:
    meta: CallMeta
    fixture: FixtureTranscript
    clip: AudioClip
    labels: dict[str, ItemStatus]
    traits: tuple[str, ...]
    recording: Recording


def _weighted[T](options: dict[T, float], rng: random.Random) -> T:
    return rng.choices(list(options), weights=list(options.values()), k=1)[0]


def render_clip(
    fixture: FixtureTranscript, duration: float, agent: Agent, female_customer: bool, recording: Recording, seed: int
) -> AudioClip:
    rng = np.random.default_rng(seed)
    frames = round(duration * RATE)
    voices = {
        Speaker.AGENT: voice_for(agent.female, AGENT_LEVEL_DBFS, rng),
        Speaker.CUSTOMER: voice_for(female_customer, CUSTOMER_LEVEL_DBFS, rng),
    }
    noise = {Speaker.AGENT: AGENT_NOISE_DBFS, Speaker.CUSTOMER: CUSTOMER_NOISE_DBFS}
    legs = {
        speaker: finish(
            render_speaker(
                [item for item in fixture.utterances if item.speaker is speaker], voices[speaker], frames, rng
            ),
            voices[speaker],
            noise[speaker],
            rng,
        )
        for speaker in (Speaker.AGENT, Speaker.CUSTOMER)
    }
    if recording is Recording.STEREO_BLEED:
        legs[Speaker.CUSTOMER] = legs[Speaker.CUSTOMER] + legs[Speaker.AGENT] * 10 ** (BLEED_DB / 20)
    agent_leg, customer_leg = legs[Speaker.AGENT], legs[Speaker.CUSTOMER]
    if recording is Recording.MONO:
        samples = ((agent_leg + customer_leg) / 2)[np.newaxis, :]
    elif recording is Recording.DUPLICATED:
        mix = (agent_leg + customer_leg) / 2
        samples = np.stack([mix, mix])
    elif recording is Recording.STEREO_AGENT_RIGHT:
        samples = np.stack([customer_leg, agent_leg])
    else:
        samples = np.stack([agent_leg, customer_leg])
    return AudioClip(np.clip(samples, -1.0, 1.0).astype(np.float32), RATE)


def _started_at(index: int, count: int, rng: random.Random) -> datetime:
    day = WORKDAYS[min(len(WORKDAYS) - 1, index * len(WORKDAYS) // max(count, 1))]
    minutes = rng.randint(0, 9 * 60 - 1)
    return datetime.combine(day, time(8, 0), WIB) + timedelta(minutes=minutes, seconds=rng.randint(0, 59))


def generate_calls(
    count: int, seed: int, rates: DefectRates, rubric: Rubric, prefix: str = "cq"
) -> Iterator[SyntheticCall]:
    rng = random.Random(seed)
    for index in range(count):
        call_type = _weighted(CALL_TYPE_WEIGHTS, rng)
        agent = rng.choice([item for item in AGENTS if item.team is TEAM_FOR[call_type]])
        started = _started_at(index, count, rng)
        cast = make_cast(agent, call_type, started.hour, rng)
        flags = draw_flags(rates, call_type, rng)
        script = build_script(call_type, cast, flags)
        call_id = f"{prefix}_{seed:04d}_{index + 1:04d}"
        timing = time_script(script, call_id, rng)
        labels = {**script.labels, **timed_labels(script, timing, rubric)}
        recording = _weighted(RECORDING_WEIGHTS, rng)
        clip = render_clip(
            timing.fixture, timing.duration, agent, cast.female_customer, recording, seed * 100_000 + index
        )
        reference = f"{PREFIX[script.direction]}-{started:%y%m%d}-{index + 1:04d}"
        channel_map = ChannelMap(agent_channel=1 if recording is Recording.STEREO_AGENT_RIGHT else 0)
        meta = CallMeta(
            call_id,
            reference,
            call_type.value,
            script.direction.value,
            agent.agent_id,
            agent.name,
            agent.team.value,
            started,
            channel_map,
        )
        yield SyntheticCall(meta, timing.fixture, clip, labels, tuple(script.traits), recording)
