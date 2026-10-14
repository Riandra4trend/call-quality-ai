# Call Quality AI

Automatic quality assurance for contact-centre calls in Indonesian financial services, with personal data redacted
before anything is stored and every flag linked to the moment in the recording that caused it.

![Call review: the waveform with labelled agent and customer lanes, a flag, redacted spans, the transcript and the scorecard](docs/screenshots/03-call-review.png)

## The problem

Banks, insurers, multifinance companies, telcos and outsourced contact centres in Indonesia record thousands of
calls a day, but a QA team can listen to only a small sample. Required disclosures, misleading promises, greeting
and empathy standards and script adherence go unchecked on most calls, and transcripts can leak national ID (NIK),
card, phone, account and OTP numbers that customers read aloud.

## What the prototype does

- **Ingest** WAV and MP3 recordings. Stereo recordings are split by channel into agent and customer, which gives
  speaker separation without a diarisation model; a channel pair that is really the same mix written twice is
  detected and treated as mono. Mono recordings are segmented with an energy voice activity detector and marked
  lower confidence. Headset bleed from one leg onto the other is suppressed
- **Recognise** speech through an adapter: faster-whisper (CTranslate2, Indonesian) on voice-activity regions only,
  or a deterministic fixture recogniser used by the tests and the demo
- **Redact** spoken numbers in Indonesian (`nol delapan satu dua`, `dua puluh tiga`, numerals, numbers split across
  two turns): NIK, card numbers (the Luhn check labels them, it never decides), phone, account and OTP or PIN,
  replaced by typed placeholders in the text and by a tone over the same time span on both audio channels, before
  storage
- **Score** each call against a versioned YAML rubric: required phrases with Indonesian normalisation, synonyms,
  wildcards and negation; forbidden phrases; timing (greeting within 15 seconds) and order (disclosure before the
  closing); dead air with announced holds excluded; talk ratio; interruptions from overlapping turns with
  backchannels excluded; a lexicon-based Indonesian sentiment trajectory; and LLM-judged items whose quotes are
  verified against the transcript before they count
- **Calibrate** the engine against human QA labels per rubric item with Cohen's kappa, raw agreement and counts,
  and decide which items may be scored automatically
- **Review** in a web app: a scored call list, a call view with a two-lane waveform, flags and redacted spans,
  a transcript whose timestamps play the audio, a scorecard whose evidence jumps to the moment, reviewer overrides
  with a required reason, and an append-only audit trail

Everything in the demo is synthetic: 160 fictional calls between agents of an invented financial group (Kenari)
and fictional customers, with fictional numbers, scripted defects and speech-shaped audio generated offline.

## Screens

| Screen | |
| --- | --- |
| Overview: volume, scores, critical failures, where calls fail, agents, the review queue | `docs/screenshots/01-overview.png` |
| Calls: filters, scores against the pass mark, failed items, review state | `docs/screenshots/02-call-list.png` |
| Call review: waveform, flags, redaction, transcript, evidence | `docs/screenshots/03-call-review.png` |
| Override with a reason, kept beside the engine's decision | `docs/screenshots/04-override-dialog.png` |
| Calibration: kappa per rubric item and the automation decision | `docs/screenshots/05-calibration.png` |

## Architecture

```
WAV or MP3 -> ingest (layout, split, VAD) -> recogniser adapter -> redaction (text and audio) -> rubric engine
           -> SQLite + masked MP3 -> FastAPI -> React QA studio
```

A uv workspace of five Python packages (`shared`, `ingest`, `engine`, `synth`, `api`) with one dependency direction,
and a Vite React TypeScript app in `web/`. `docs/architecture.md` describes the stages and the decisions behind
them; `docs/design-system.md` the interface; `docs/api.md` the endpoints and error codes.

## Run it on Windows

Prerequisites: uv 0.12 (it installs Python 3.12 from `.python-version`), Node 24 and npm. No GPU, Docker or API key
is needed. `make` is optional: every target is an npm script.

```
npm run setup        # uv sync + npm ci in web/
npm run seed         # synthetic demo data: 160 calls and a 120-call calibration run, about three minutes
npm run api          # API on http://127.0.0.1:8000 (keep it running)
npm run web          # in a second terminal: the QA studio on http://localhost:5173
```

To process your own recording: `npm run ingest -- path/to/call.wav --transcript fixture.json` with the fake
recogniser, or install the real one (`npm run asr:setup`, `npm run asr:model`) and run
`ASR_ENGINE=faster-whisper npm run ingest -- path/to/call.wav`.

## Test and check

```
npm run test         # pytest (all Python packages) and Vitest (two workers)
npm run check        # Ruff, the repository text rules, Biome, mypy strict, tsc
npm run build        # production build of the web app
npm run ci           # all of the above plus docker compose config validation
npm run screenshots  # Playwright screenshots of a running preview and API
npm run measure:vad  # how many scripted utterances the stereo VAD finds on 40 generated calls
```

## Status

A working prototype on synthetic data. The engine, API and web app are built and tested end to end, but nothing has
been run on real recordings, real QA labels or real users. `docs/status.md` lists what is implemented, how it is
tested, what is not validated and the known limits.
