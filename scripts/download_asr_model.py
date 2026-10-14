"""Download a small faster-whisper model into ``models/`` (git-ignored) for the optional real-ASR path.

The default is ``Systran/faster-whisper-tiny`` (about 75 MB, the CTranslate2 conversion of OpenAI Whisper tiny,
MIT licence). ``--size base`` fetches the base model (about 145 MB). The files come from the Hugging Face Hub
through ``huggingface_hub``, which faster-whisper installs; run ``npm run asr:setup`` first.

Usage: ``uv run python scripts/download_asr_model.py [--size tiny|base]``
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REPOSITORIES = {"tiny": "Systran/faster-whisper-tiny", "base": "Systran/faster-whisper-base"}
FILES = ["config.json", "model.bin", "tokenizer.json", "vocabulary.*"]


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--size", choices=sorted(REPOSITORIES), default="tiny")
    arguments = parser.parse_args()
    try:
        from huggingface_hub import snapshot_download
    except ImportError:
        print("huggingface_hub is missing: run `npm run asr:setup` (uv sync --extra asr) first")
        return 1
    target = ROOT / "models" / f"faster-whisper-{arguments.size}"
    snapshot_download(REPOSITORIES[arguments.size], local_dir=target, allow_patterns=FILES)
    print(f"model ready in {target.relative_to(ROOT)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
