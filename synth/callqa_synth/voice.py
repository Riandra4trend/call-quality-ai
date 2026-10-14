"""Speech-like audio for synthetic calls: unintelligible, but shaped like speech where the pipeline looks.

Each syllable is a harmonic series on a gliding pitch, shaped by the formants of the vowel the text spells there
(``selamat`` gives e, a, a), with a short noise burst for the consonant and a smooth envelope. Pitch falls across
an utterance and rises at a question. Each channel is band-limited to the 300 to 3400 Hz telephone band, set to
its speaker's level and given a line-noise floor; optionally the agent leaks onto the customer channel as headset
bleed. It is not speech anyone can understand, which is why the recogniser in the demo is the fixture fake.
"""

from __future__ import annotations

import re
from dataclasses import dataclass

import numpy as np

from callqa_engine.asr.fixture import FixtureUtterance, FixtureWord
from callqa_ingest.fft import fast_length

RATE = 8000
VOWEL_FORMANTS = {
    "a": (730.0, 1150.0, 2500.0),
    "i": (300.0, 2250.0, 2950.0),
    "u": (330.0, 900.0, 2300.0),
    "e": (480.0, 1850.0, 2550.0),
    "o": (520.0, 900.0, 2450.0),
}
BANDWIDTHS = np.array([90.0, 120.0, 160.0])
GAINS = np.array([1.0, 0.55, 0.3])
TOP_HZ = 3600.0
BAND_HZ = (300.0, 3400.0)
ATTACK_S, RELEASE_S, BURST_S = 0.012, 0.03, 0.025
VOICED_SHARE = 0.86
DIGIT_VOWELS = "auiea"
_VOWELS = re.compile(r"ai|au|oi|[aiueo]")


@dataclass(frozen=True, slots=True)
class Voice:
    f0: float
    formant_scale: float
    level_dbfs: float


def voice_for(female: bool, level_dbfs: float, rng: np.random.Generator) -> Voice:
    f0 = rng.uniform(195.0, 235.0) if female else rng.uniform(105.0, 140.0)
    return Voice(f0, 1.12 if female else 1.0, level_dbfs)


def vowels_of(word: str) -> list[str]:
    digits = sum(character.isdigit() for character in word)
    if digits:
        return [DIGIT_VOWELS[index % len(DIGIT_VOWELS)] for index in range(max(1, round(digits * 1.8)))]
    found = [group[0] for group in _VOWELS.findall(word.lower())]
    return found or ["a"]


def _envelope(count: int) -> np.ndarray:
    envelope = np.ones(count)
    attack, release = min(round(ATTACK_S * RATE), count // 2), min(round(RELEASE_S * RATE), count // 2)
    if attack:
        envelope[:attack] = 0.5 - 0.5 * np.cos(np.pi * np.arange(attack) / attack)
    if release:
        envelope[count - release :] = 0.5 + 0.5 * np.cos(np.pi * np.arange(release) / release)
    return envelope


def syllable(
    vowel: str, pitch: tuple[float, float], length: float, voice: Voice, rng: np.random.Generator
) -> np.ndarray:
    count = max(8, round(length * RATE))
    t = np.arange(count) / RATE
    start, end = pitch
    phase = 2 * np.pi * (start * t + (end - start) * t * t / (2 * length))
    mean_f0 = (start + end) / 2
    harmonics = np.arange(1, int(TOP_HZ / max(start, end)) + 1)
    formants = np.array(VOWEL_FORMANTS[vowel]) * voice.formant_scale
    frequencies = harmonics[:, None] * mean_f0
    shape = np.sum(GAINS * np.exp(-0.5 * ((frequencies - formants) / BANDWIDTHS) ** 2), axis=1) + 0.02
    shape = shape / harmonics**0.3
    offsets = rng.uniform(0, 2 * np.pi, harmonics.shape[0])
    wave = np.sum(shape[:, None] * np.sin(harmonics[:, None] * phase[None, :] + offsets[:, None]), axis=0)
    wave *= _envelope(count)
    if rng.random() < 0.7:
        burst = min(round(BURST_S * RATE), count)
        noise = np.diff(rng.standard_normal(burst + 1)) * 0.25 * float(np.max(np.abs(wave)))
        wave[:burst] += noise * np.linspace(1.0, 0.0, burst)
    return wave


def _place(channel: np.ndarray, start: float, samples: np.ndarray) -> None:
    begin = round(start * RATE)
    end = min(channel.shape[0], begin + samples.shape[0])
    if end > begin:
        channel[begin:end] += samples[: end - begin]


def render_word(
    channel: np.ndarray, word: FixtureWord, pitch: tuple[float, float], voice: Voice, rng: np.random.Generator
) -> None:
    vowels = vowels_of(word.text)
    step = (word.end - word.start) / len(vowels)
    for index, vowel in enumerate(vowels):
        share = (index + 0.5) / len(vowels)
        f0 = (pitch[0] + (pitch[1] - pitch[0]) * share) * rng.uniform(0.95, 1.05)
        glide = (f0, f0 * rng.uniform(0.96, 1.04))
        _place(channel, word.start + index * step, syllable(vowel, glide, step * VOICED_SHARE, voice, rng))


def render_utterance(channel: np.ndarray, utterance: FixtureUtterance, voice: Voice, rng: np.random.Generator) -> None:
    question = utterance.text.rstrip().endswith("?")
    span = max(utterance.end - utterance.start, 1e-3)
    for word in utterance.words:
        position = (word.start - utterance.start) / span
        start = voice.f0 * (1.08 - 0.16 * position)
        end = voice.f0 * (1.08 - 0.16 * (word.end - utterance.start) / span)
        if question and word is utterance.words[-1]:
            end = voice.f0 * 1.2
        render_word(channel, word, (start, end), voice, rng)


def telephone_band(signal: np.ndarray) -> np.ndarray:
    size = fast_length(signal.shape[0])
    spectrum = np.fft.rfft(signal, n=size)
    frequencies = np.fft.rfftfreq(size, 1 / RATE)
    low, high = BAND_HZ
    rise = np.clip((frequencies - low * 0.7) / (low * 0.3), 0, 1)
    fall = np.clip((high * 1.08 - frequencies) / (high * 0.08), 0, 1)
    return np.fft.irfft(spectrum * rise * fall, n=size)[: signal.shape[0]]


def finish(signal: np.ndarray, voice: Voice, noise_dbfs: float, rng: np.random.Generator) -> np.ndarray:
    shaped = telephone_band(signal)
    active = np.abs(shaped) > 1e-3 * float(np.max(np.abs(shaped)) or 1.0)
    rms = float(np.sqrt(np.mean(np.square(shaped[active])))) if np.any(active) else 1.0
    level = shaped * (10 ** (voice.level_dbfs / 20) / max(rms, 1e-9))
    return level + rng.standard_normal(signal.shape[0]) * 10 ** (noise_dbfs / 20)


def render_speaker(
    utterances: list[FixtureUtterance], voice: Voice, frames: int, rng: np.random.Generator
) -> np.ndarray:
    channel = np.zeros(frames)
    for utterance in utterances:
        render_utterance(channel, utterance, voice, rng)
    return channel
