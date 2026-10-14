# Status

Version 0.1.0, 14 October 2026. A working prototype that runs offline on synthetic data. Nothing here has met a
real recording, a real QA analyst or a real customer, and the sections below keep those apart from what was
measured.

## Implemented

| Area | What exists | Where |
| --- | --- | --- |
| Ingest | WAV and MP3 through libsndfile; stereo, duplicated-mono, mono and silent-leg detection with a per-trunk channel map; energy VAD with an adaptive floor, hysteresis and 20 dB bleed suppression; mono marked confidence 0.6; FFT resampling; tone masking; waveform peaks | `ingest/callqa_ingest/` |
| Recognition | The `AsrEngine` port; `FixtureAsr`, the deterministic fake used by tests and the demo; `FasterWhisperAsr` on VAD regions only with word timestamps and a guard against decoding loops; a model download script | `engine/callqa_engine/asr/`, `scripts/download_asr_model.py` |
| Redaction | Spoken Indonesian numbers (digits read one by one, `belas`, `puluh`, `ratus`, numerals, numbers split across two turns) labelled NIK, card, phone, account or OTP from context and structure; Luhn and NIK checks label, never decide; typed placeholders in text and a tone over the same span on both channels before anything is stored | `engine/callqa_engine/redaction/` |
| Rubric engine | A versioned YAML rubric (`layanan-keuangan-id` v3, 15 items, 7 item types): required and forbidden phrases with normalisation, synonyms, wildcards and negation; timing and order; dead air with announced holds excluded; talk ratio; interruptions; a lexicon-based sentiment trajectory; judged items; critical items and a weighted score | `rubrics/`, `engine/callqa_engine/rubric/` |
| Judged items | The judge port, a keyword fake, an OpenAI-compatible adapter, and quote verification (line, words, speaker, time) before a verdict counts | `engine/callqa_engine/judge/` |
| Calibration | Cohen's kappa (unweighted, linear, quadratic), Landis and Koch bands, a per-item decision (automate at 0.8, suggest at 0.6, manual below, insufficient under 10 calls or no contrast) | `engine/callqa_engine/calibration.py`, `calibration_report.py` |
| API | FastAPI over SQLite: calls, detail, redacted audio with range requests, waveform, audit, overrides, review completion and reopening, playback audit, overview, calibration, rubric, `/health` with the version; one error envelope; structured JSON logs with redaction | `api/callqa_api/`, `docs/api.md`, `docs/openapi.json` |
| Web app | Overview, call list with filters, call review (two-lane waveform with flags and redacted spans, player, transcript, scorecard with evidence, conversation metrics, audit trail), override dialog, calibration, rubric; English and Indonesian | `web/src/` |
| Synthetic data | Scripted Indonesian calls of 7 types with defects, human labels and speech-shaped stereo or mono audio | `synth/callqa_synth/` |
| Packaging | Dockerfiles and `docker-compose.yml`, validated with `docker compose config` only | `Dockerfile`, `web/Dockerfile`, `docker-compose.yml` |

## Tested, and how

Results from 14 October 2026 on a Windows 11 machine, CPU only, no network needed once dependencies are installed.

| Command | Result |
| --- | --- |
| `uv run pytest` | 225 passed, 1 skipped in 43 s without the optional model (as in CI); 226 passed with faster-whisper and `models/faster-whisper-tiny` installed. By package: shared 26, ingest 37, engine 119, synth 24, api 20 |
| `npm --prefix web run test` | 70 passed in 8 files (Vitest, jsdom, two workers) |
| `uv run ruff check .`, `uv run ruff format --check .` | Clean |
| `uv run python scripts/check_text.py` | Clean: no em or en dash in any text file, no Markdown list item ending in a full stop |
| `uv run mypy` | Strict, no issues |
| `npm --prefix web run lint`, `npm --prefix web run typecheck` | Biome clean, both TypeScript configs clean |
| `npm run build` | Production build of the web app succeeds |
| `docker compose --env-file .env.example config --quiet` | Valid. No image was built and no container started |

What the tests pin down:

- Privacy: the seeded SQLite files are scanned byte by byte for every number spoken in the synthetic calls; masked audio holds only the tone inside each span; log lines drop sensitive keys and digit runs
- Ingest: layout decisions including a duplicated mix and a silent leg, VAD on generated signals including headset bleed, tone masking, resampling, MP3 round trips
- Redaction: spoken-number parsing, each number kind, numbers split across turns, checksums that label without deciding, audio spans from word timestamps
- Rubric: every item type, timing and order, negation, synonyms, mono handling, critical items and the score
- Judged items: verification rejects an unknown line, a quote not in the line, the wrong speaker and a shifted time; a misquoting judge sends the item to review; the OpenAI-compatible adapter is exercised against a mock HTTP transport
- Calibration: kappa against hand-computed tables, bands and decisions
- API: filters and paging, the error envelope, typed 404s, range requests, reviewer header, override validation, rescoring, review completion, append-only audit triggers, a 500 that keeps the request id
- Web: token contrast ratios, English and Indonesian catalogues with the same keys, the API client's error handling, transcript segmentation, chart geometry, and component tests for the transcript, the scorecard and the override dialog
- Screens: `docs/screenshots/` were captured with Playwright (`npm run screenshots`) from the production build and the API serving the seeded demo data

Measurements, each on synthetic input:

- Voice activity: 644 of 644 scripted utterances fall inside a detected region of the right speaker (0.1 s tolerance) on the 33 stereo calls among 40 generated with seed 2026, in about 18 s (`npm run measure:vad`)
- Calibration on 120 labelled synthetic calls: call outcome kappa 0.68 with 84.2% raw agreement; score bands A to D, quadratic weighted kappa 0.69 with 94.1% raw agreement; 9 of 15 items reach 0.8, 4 are suggest-only, 2 lack contrast. Every disagreement traces back to a variant written to be hard (paraphrased disclosure, verification, empathy or promises, informal greetings, polite but unhappy endings, a promise that sounds like a next step), so these numbers compare the engine with the generator's intent, not with human analysts
- Real recogniser (`npm run asr:sample`): faster-whisper tiny, int8 on CPU with two threads, on a 56 s stereo 8 kHz sample that Windows' English voices (Zira, David) read from an Indonesian script. Layout stereo, 21 speech regions, 11 segments with timestamps, word error rate 0.654 against the script. Before the loop guard it was 1.79, because the model repeated one word until its decoding window ran out while the customer read a card number. The number was not recognised, so nothing was redacted
- Demo seed: 160 calls and a 120-call calibration run in about 180 s

## Not validated

- Real recordings: no real contact-centre audio has been processed. Recognition accuracy on Indonesian telephone speech (8 kHz, regional accents, code-switching, line noise) is unknown; the only real-recogniser run used English synthetic voices
- Real QA labels: every kappa above comes from synthetic labels. Which items can be automated has to be decided again on an analyst-scored sample
- A real LLM judge: only the keyword fake has produced verdicts. The OpenAI-compatible adapter has never called a live model
- Users: no QA reviewer has used the app; there has been no usability test
- Scale and operations: no load test, SQLite on one node, no deployment, Docker images never built or run
- Security and compliance: no security review, no penetration test, and no legal review against Indonesian personal data protection law or financial regulators' rules

## Known limits

- Redaction covers spoken numbers only. Names, dates of birth, addresses, email addresses and a mother's maiden name stay in the transcript and the audio
- Audio masking follows the transcript: a number the recogniser misses stays audible, as the real-recogniser sample shows
- Speaker separation needs stereo recordings. On mono calls every line is an unknown speaker, and speaker-dependent items go to review or are not applicable
- Phrase rules are lexical. A paraphrase is missed until it is added to the synonyms: 14 of the 35 recording-disclosure failures in calibration were paraphrases the labels accept
- Sentiment is a small Indonesian lexicon over text, with no prosody and no sarcasm
- The loop guard is a heuristic: more than 20 repeats of one word, or more than 4 to 6 of a two- to four-word phrase, count as a loop
- The reviewer is a trusted `X-Reviewer` header chosen from a list. There is no authentication, no roles, no retention policy and no encryption at rest
- The demo audio is speech-shaped, not intelligible: the demo transcripts come from the scripts through the fixture recogniser
