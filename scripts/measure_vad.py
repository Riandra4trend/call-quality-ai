"""Measure how many scripted utterances the stereo voice activity detector finds on generated calls.

Generates calls with the demo mix, keeps those whose layout is detected as stereo, and counts the scripted
utterances that lie inside a detected region of the right speaker, with 0.1 s of tolerance. The audio is synthetic
and speech-shaped: the number says the detector and the generator agree, not how it does on real telephone
recordings.

Usage: ``uv run python scripts/measure_vad.py [--calls 40] [--seed 2026]``
"""

from __future__ import annotations

import argparse
import json
import sys
import time
from pathlib import Path

from callqa_engine.rubric.loader import load_rubric
from callqa_ingest.channels import detect_layout, split_channels
from callqa_ingest.vad import detect_two_party_speech
from callqa_shared.speech import ChannelLayout, Speaker
from callqa_synth.dataset import generate_calls
from callqa_synth.defects import DEMO_RATES

ROOT = Path(__file__).resolve().parents[1]
RUBRIC = ROOT / "rubrics" / "financial-services-id.yaml"
TOLERANCE_S = 0.1
PARTIES = (Speaker.AGENT, Speaker.CUSTOMER)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--calls", type=int, default=40)
    parser.add_argument("--seed", type=int, default=2026)
    arguments = parser.parse_args()
    started = time.perf_counter()
    stereo = found = total = 0
    missed: list[str] = []
    for call in generate_calls(arguments.calls, arguments.seed, DEMO_RATES, load_rubric(RUBRIC)):
        layout = detect_layout(call.clip, call.meta.channel_map)
        if layout.layout is not ChannelLayout.STEREO:
            continue
        stereo += 1
        channels = split_channels(call.clip, call.meta.channel_map)
        regions = detect_two_party_speech(channels, call.clip.sample_rate, layout.confidence)
        for utterance in (item for item in call.fixture.utterances if item.speaker in PARTIES):
            total += 1
            inside = any(
                region.start - TOLERANCE_S <= utterance.start and utterance.end <= region.end + TOLERANCE_S
                for region in regions[utterance.speaker]
            )
            found += inside
            if not inside:
                missed.append(f"{call.meta.call_id} {utterance.speaker.value} at {utterance.start:.1f} s")
    summary = {
        "calls": arguments.calls,
        "seed": arguments.seed,
        "stereo_calls": stereo,
        "utterances": total,
        "inside_a_region": found,
        "missed": missed,
        "seconds": round(time.perf_counter() - started, 1),
    }
    print(json.dumps(summary, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
