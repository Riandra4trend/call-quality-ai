"""The demo dataset: synthetic calls through the real pipeline into storage, then a calibration run.

The synthetic audio is speech-shaped but not intelligible, so seeding always uses the fixture recogniser, whatever
``ASR_ENGINE`` says. Each synthetic call is generated, processed and stored one at a time, so memory stays flat
however many calls are seeded. Its fixture transcript (which still holds the spoken numbers) lives only in memory
for the fake recogniser and is never written. A few reviewer decisions are then made through the same store
functions the API uses, by fictional reviewers, so the review screens have a history to show. The stand-in judge
misquotes one verdict in ``DEMO_MISQUOTE_EVERY`` here, so the quote check visibly sends items to the queue.
"""

from __future__ import annotations

import logging
import shutil
import time
from collections.abc import Callable
from dataclasses import dataclass

from callqa_engine.asr.fake import FixtureAsr
from callqa_engine.calibration_report import LabelledCall, calibrate
from callqa_engine.pipeline import Pipeline
from callqa_engine.rubric.engine import RubricEngine
from callqa_engine.rubric.results import ItemStatus
from callqa_shared.speech import ChannelLayout
from callqa_synth.dataset import generate_calls
from callqa_synth.defects import CALIBRATION_RATES, DEMO_RATES

from ..db.connection import connect, migrate
from ..settings import Settings
from ..store import review
from ..store.calibration import save_report
from ..store.writer import save_call
from .wiring import build_engine

log = logging.getLogger(__name__)

REVIEWERS = ("Dewi Lestari", "Rizky Hidayat")
DEMO_MISQUOTE_EVERY = 15
CALIBRATION_PREFIX = "cal"
DB_SIDECARS = ("-wal", "-shm")
Progress = Callable[[int, int], None]


@dataclass(frozen=True, slots=True)
class SeedSummary:
    calls: int
    calibration_calls: int
    seconds: float
    outcome_kappa: float | None


@dataclass(frozen=True, slots=True)
class DemoDecision:
    trait: str
    item_id: str
    status: ItemStatus
    reason: str


DECISIONS = (
    DemoDecision(
        "informal_greeting",
        "greeting",
        ItemStatus.PASS,
        "Agent opened with a time-of-day greeting in short form; our standard accepts it.",
    ),
    DemoDecision(
        "paraphrased_disclosure",
        "recording-disclosure",
        ItemStatus.PASS,
        "Recording was disclosed in other words before the closing; accepted.",
    ),
    DemoDecision(
        "paraphrased_empathy",
        "empathy",
        ItemStatus.PASS,
        "Agent acknowledged the customer's worry in her own words; empathy shown.",
    ),
)


def reset_data(settings: Settings) -> None:
    for suffix in ("", *DB_SIDECARS):
        settings.db_path.with_name(settings.db_path.name + suffix).unlink(missing_ok=True)
    shutil.rmtree(settings.audio_dir, ignore_errors=True)


def run_calibration(settings: Settings, engine: RubricEngine) -> tuple[int, float | None]:
    labelled = []
    for call in generate_calls(
        settings.calibration_calls, settings.seed + 1, CALIBRATION_RATES, engine.rubric, CALIBRATION_PREFIX
    ):
        processed = Pipeline(FixtureAsr(call.fixture), engine).process(call.clip, call.meta)
        labelled.append(LabelledCall(call.meta.call_id, processed.scorecard, call.labels))
    report = calibrate(labelled)
    connection = connect(settings.db_path)
    try:
        save_report(connection, report, engine.rubric.id, engine.rubric.version)
    finally:
        connection.close()
    return report.calls, report.outcome.kappa


def _review_examples(settings: Settings, examples: dict[str, list[str]], mono: list[str]) -> None:
    connection = connect(settings.db_path)
    try:
        for index, decision in enumerate(DECISIONS):
            for call_id in examples.get(decision.trait, [])[:2]:
                reviewer = REVIEWERS[index % len(REVIEWERS)]
                current = connection.execute(
                    "SELECT status FROM item_results WHERE call_id = ? AND item_id = ?", (call_id, decision.item_id)
                ).fetchone()
                if current is None or current["status"] == decision.status.value:
                    continue
                review.override_item(connection, call_id, decision.item_id, decision.status, decision.reason, reviewer)
                pending = connection.execute(
                    "SELECT 1 FROM item_results WHERE call_id = ? AND status = 'needs_review'", (call_id,)
                ).fetchone()
                if pending is None:
                    review.complete_review(connection, call_id, reviewer)
        for call_id in mono[:1]:
            review.record_playback(connection, call_id, REVIEWERS[0], 0.0)
    finally:
        connection.close()


def seed_demo(settings: Settings, progress: Progress | None = None) -> SeedSummary:
    started = time.perf_counter()
    reset_data(settings)
    migrate(settings.db_path)
    engine = build_engine(settings.model_copy(update={"fake_judge_misquote_every": DEMO_MISQUOTE_EVERY}))
    examples: dict[str, list[str]] = {}
    mono: list[str] = []
    connection = connect(settings.db_path)
    try:
        for index, call in enumerate(generate_calls(settings.demo_calls, settings.seed, DEMO_RATES, engine.rubric)):
            processed = Pipeline(FixtureAsr(call.fixture), engine).process(call.clip, call.meta)
            save_call(connection, processed, settings.audio_dir)
            for trait in call.traits:
                examples.setdefault(trait, []).append(call.meta.call_id)
            if processed.layout.layout is not ChannelLayout.STEREO:
                mono.append(call.meta.call_id)
            if progress is not None:
                progress(index + 1, settings.demo_calls)
    finally:
        connection.close()
    _review_examples(settings, examples, mono)
    calibration_calls, kappa = run_calibration(settings, engine)
    seconds = round(time.perf_counter() - started, 1)
    log.info(
        "demo seeded", extra={"calls": settings.demo_calls, "calibration_calls": calibration_calls, "seconds": seconds}
    )
    return SeedSummary(settings.demo_calls, calibration_calls, seconds, kappa)
