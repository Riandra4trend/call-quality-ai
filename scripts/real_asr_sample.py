"""Run the real recogniser (faster-whisper) on a generated two-leg sample and report what it heard.

The sample is a short Indonesian card-blocking call read by the speech voices built into Windows (System.Speech,
through PowerShell), agent on the left channel and customer on the right, at 8 kHz like a telephone recording.
Windows only ships English voices by default, so the Indonesian is read with English pronunciation: this measures
the plumbing (VAD regions, chunking, timestamps, redaction on real recogniser output), not Indonesian accuracy.

Usage: ``uv run python scripts/real_asr_sample.py [--model models/faster-whisper-tiny] [--audio call.wav]``
Prints one line per recognised segment, then a JSON summary with the word error rate against the script.
"""

from __future__ import annotations

import argparse
import json
import os
import subprocess
import sys
import tempfile
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_MODEL = ROOT / "models" / "faster-whisper-tiny"
SAMPLE = ROOT / "models" / "sample" / "sapi-call.wav"
RATE = 8000
GAP_S = 0.6
VOICES = {"agent": "Microsoft Zira Desktop", "customer": "Microsoft David Desktop"}
SCRIPT = (
    ("agent", "Selamat pagi, terima kasih telah menghubungi Kenari Care, dengan saya Rina, ada yang bisa saya bantu?"),
    ("customer", "Pagi Mbak, kartu kredit saya hilang, tolong diblokir sekarang."),
    ("agent", "Baik Pak, panggilan ini direkam. Untuk verifikasi data, boleh disebutkan nomor kartunya?"),
    ("customer", "Nomor kartunya empat satu satu satu, satu satu satu satu, satu satu satu satu, satu satu satu satu."),
    ("agent", "Terima kasih, kartu Bapak sudah kami blokir. Kartu pengganti dikirim dalam tiga hari kerja."),
    ("customer", "Terima kasih banyak Mbak."),
    ("agent", "Terima kasih telah menghubungi Kenari Care, selamat beraktivitas."),
)
POWERSHELL = (
    "Add-Type -AssemblyName System.Speech; "
    "$s = New-Object System.Speech.Synthesis.SpeechSynthesizer; "
    "$s.SelectVoice($env:VOICE); $s.Rate = -1; "
    "$f = New-Object System.Speech.AudioFormat.SpeechAudioFormatInfo(16000, "
    "[System.Speech.AudioFormat.AudioBitsPerSample]::Sixteen, [System.Speech.AudioFormat.AudioChannel]::Mono); "
    "$s.SetOutputToWaveFile($env:OUT, $f); $s.Speak($env:TEXT); $s.Dispose()"
)


def speak(text: str, voice: str, out: Path) -> np.ndarray:
    from callqa_ingest.audio import load_audio
    from callqa_ingest.resample import resample

    env = {**os.environ, "VOICE": voice, "OUT": str(out), "TEXT": text}
    subprocess.run(["powershell", "-NoProfile", "-Command", POWERSHELL], check=True, env=env, capture_output=True)
    clip = load_audio(out)
    return resample(clip.channel(0), clip.sample_rate, RATE)


def generate(path: Path) -> None:
    from callqa_ingest.audio import AudioClip, write_audio

    legs: dict[str, list[np.ndarray]] = {"agent": [], "customer": []}
    cursor = int(0.5 * RATE)
    with tempfile.TemporaryDirectory() as folder:
        for index, (speaker, text) in enumerate(SCRIPT):
            voice = speak(text, VOICES[speaker], Path(folder) / f"turn{index}.wav")
            silence = np.zeros(cursor, dtype=np.float32)
            other = "customer" if speaker == "agent" else "agent"
            legs[speaker].append(np.concatenate([silence, voice]))
            legs[other].append(np.zeros(cursor + voice.shape[0], dtype=np.float32))
            cursor = int(GAP_S * RATE)
    agent, customer = np.concatenate(legs["agent"]), np.concatenate(legs["customer"])
    noise = np.random.default_rng(3).standard_normal((2, agent.shape[0])).astype(np.float32) * 10 ** (-60 / 20)
    write_audio(AudioClip(np.stack([agent, customer]) * 0.8 + noise, RATE), path)


def word_error_rate(reference: list[str], hypothesis: list[str]) -> float:
    previous = list(range(len(hypothesis) + 1))
    for row, word in enumerate(reference, start=1):
        current = [row]
        for column, guess in enumerate(hypothesis, start=1):
            current.append(min(previous[column] + 1, current[column - 1] + 1, previous[column - 1] + (word != guess)))
        previous = current
    return previous[-1] / max(len(reference), 1)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--model", type=Path, default=DEFAULT_MODEL)
    parser.add_argument("--audio", type=Path, default=None)
    arguments = parser.parse_args()
    if not (arguments.model / "model.bin").exists():
        print("model missing: run `npm run asr:setup` then `npm run asr:model`")
        return 1
    from callqa_engine.asr.whisper import FasterWhisperAsr
    from callqa_engine.redaction.redact import redact
    from callqa_engine.text.normalise import canonical_text
    from callqa_ingest.audio import load_audio
    from callqa_ingest.channels import detect_layout, split_channels
    from callqa_ingest.vad import detect_two_party_speech
    from callqa_shared.speech import Speaker

    audio = arguments.audio or SAMPLE
    if arguments.audio is None:
        audio.parent.mkdir(parents=True, exist_ok=True)
        generate(audio)
    clip = load_audio(audio)
    layout = detect_layout(clip)
    channels = split_channels(clip)
    regions = detect_two_party_speech(channels, clip.sample_rate, layout.confidence)
    asr = FasterWhisperAsr(arguments.model)
    segments = [
        segment
        for speaker in (Speaker.AGENT, Speaker.CUSTOMER)
        for segment in asr.transcribe(channels[speaker], clip.sample_rate, regions[speaker], speaker)
    ]
    result = redact(segments)
    for line in result.lines:
        print(f"{line.start:6.1f}-{line.end:6.1f} {line.speaker.value:8s} {line.text}")
    heard = canonical_text(" ".join(segment.text for segment in sorted(segments, key=lambda item: item.start)))
    expected = canonical_text(" ".join(text for _, text in SCRIPT))
    summary = {
        "audio": audio.name,
        "model": arguments.model.name,
        "layout": layout.layout.value,
        "regions": {speaker.value: len(found) for speaker, found in regions.items()},
        "segments": len(segments),
        "redacted_spans": len(result.spans),
        "word_error_rate": None if arguments.audio else round(word_error_rate(expected.split(), heard.split()), 3),
    }
    print(json.dumps(summary, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
