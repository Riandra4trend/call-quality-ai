"""Command line: ``serve``, ``seed``, ``calibrate``, ``ingest`` and ``export-openapi``. Progress goes to the log."""

from __future__ import annotations

import argparse
import json
import logging
import sys
from collections.abc import Sequence
from datetime import datetime
from pathlib import Path

import uvicorn

from callqa_engine.asr.fixture import load_fixture
from callqa_engine.pipeline import CallMeta, Pipeline
from callqa_ingest.audio import load_audio
from callqa_ingest.channels import ChannelMap
from callqa_shared.logs import configure_logging
from callqa_synth.dataset import WIB

from .app import create_app
from .db.connection import connect, migrate
from .messages import SERVICE_NAME
from .services.seeding import run_calibration, seed_demo
from .services.wiring import build_asr, build_engine
from .settings import Settings, load_settings
from .store.writer import save_call

log = logging.getLogger("callqa_api.cli")
PROGRESS_EVERY = 20


def _progress(done: int, total: int) -> None:
    if done % PROGRESS_EVERY == 0 or done == total:
        log.info("seeding", extra={"done": done, "total": total})


def _seed(settings: Settings, arguments: argparse.Namespace) -> int:
    changes = {
        key: value
        for key, value in (("demo_calls", arguments.calls), ("calibration_calls", arguments.calibration_calls))
        if value
    }
    summary = seed_demo(settings.model_copy(update=changes), _progress)
    log.info(
        "seed finished", extra={"calls": summary.calls, "seconds": summary.seconds, "kappa": summary.outcome_kappa}
    )
    return 0


def _ingest(settings: Settings, arguments: argparse.Namespace) -> int:
    fixture = load_fixture(arguments.transcript) if arguments.transcript else None
    engine = build_engine(settings)
    meta = CallMeta(
        call_id=arguments.call_id or arguments.audio.stem,
        reference=arguments.reference or arguments.audio.stem.upper(),
        call_type=arguments.call_type,
        direction=arguments.direction,
        agent_id=arguments.agent_id,
        agent_name=arguments.agent_name,
        team=arguments.team,
        started_at=datetime.now(WIB),
        channel_map=ChannelMap(agent_channel=arguments.agent_channel),
    )
    if fixture is not None:
        fixture = fixture.model_copy(update={"call_id": meta.call_id})
    processed = Pipeline(build_asr(settings, fixture), engine).process(load_audio(arguments.audio), meta)
    migrate(settings.db_path)
    connection = connect(settings.db_path)
    try:
        save_call(connection, processed, settings.audio_dir)
    finally:
        connection.close()
    log.info("call ingested", extra={"call_id": meta.call_id, "score": processed.scorecard.score})
    return 0


def _parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="callqa_api", description="Call Quality AI review API and tools")
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("serve", help="run the API")
    seed = commands.add_parser("seed", help="replace the data folder with the synthetic demo set and calibrate")
    seed.add_argument("--calls", type=int, default=0)
    seed.add_argument("--calibration-calls", type=int, default=0)
    commands.add_parser("calibrate", help="score the labelled synthetic sample again, after a rubric change")
    ingest = commands.add_parser("ingest", help="process one WAV or MP3 recording and store the redacted result")
    ingest.add_argument("audio", type=Path)
    ingest.add_argument("--transcript", type=Path, help="fixture transcript for ASR_ENGINE=fake")
    ingest.add_argument("--call-id", default="")
    ingest.add_argument("--reference", default="")
    ingest.add_argument("--call-type", default="card_billing")
    ingest.add_argument("--direction", default="inbound")
    ingest.add_argument("--agent-id", default="agt-00")
    ingest.add_argument("--agent-name", default="Unassigned agent")
    ingest.add_argument("--team", default="Card services")
    ingest.add_argument("--agent-channel", type=int, choices=(0, 1), default=0)
    export = commands.add_parser("export-openapi", help="write the OpenAPI document")
    export.add_argument("path", type=Path)
    return parser


def main(argv: Sequence[str] | None = None) -> int:
    arguments = _parser().parse_args(argv)
    settings = load_settings()
    configure_logging(SERVICE_NAME, settings.env, settings.log_level)
    if arguments.command == "serve":
        uvicorn.run(create_app(settings), host=settings.host, port=settings.port, log_config=None)
        return 0
    if arguments.command == "seed":
        return _seed(settings, arguments)
    if arguments.command == "calibrate":
        migrate(settings.db_path)
        calls, kappa = run_calibration(settings, build_engine(settings))
        log.info("calibration finished", extra={"calls": calls, "kappa": kappa})
        return 0
    if arguments.command == "ingest":
        return _ingest(settings, arguments)
    document = create_app(settings).openapi()
    arguments.path.write_text(json.dumps(document, indent=2) + "\n", encoding="utf-8", newline="\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
