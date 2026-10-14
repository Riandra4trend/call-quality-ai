# Architecture

Call Quality AI turns a call recording into a redacted, scored and reviewable record. It is a Python workspace of
five small packages with one dependency direction, a SQLite-backed API, and a React web app.

```
recording (WAV or MP3)
   |
   v
ingest: decode -> layout check -> stereo split or mono mix -> voice activity per channel (bleed suppressed)
   |
   v
engine: recogniser adapter per channel and region -> raw segments (in memory only)
   |      -> PII detection on Indonesian digit runs -> redacted lines + audio spans
   |      -> tone over the spans on every channel
   |      -> rubric engine (phrases, timing, order, dead air, talk ratio, interruptions, sentiment, LLM items)
   |      -> scorecard + conversation metrics + sentiment trajectory
   v
api: store ProcessedCall (redacted lines, masked MP3, spans without values, results) -> REST -> web QA studio
```

## Components

| Package | Responsibility | Key modules |
| --- | --- | --- |
| `shared/callqa_shared` | The vocabulary: version, JSON logging with redaction, speakers, time spans | `logs.py`, `speech.py`, `version.py` |
| `ingest/callqa_ingest` | Audio in and out: libsndfile decoding (no FFmpeg), band-limited resampling, layout detection, channel split, VAD, tone masking, waveform peaks | `audio.py`, `channels.py`, `vad.py`, `tone.py`, `resample.py` |
| `engine/callqa_engine` | Everything that turns audio into a scorecard | `asr/`, `redaction/`, `text/`, `rubric/`, `judge/`, `metrics.py`, `sentiment.py`, `calibration*.py`, `pipeline.py` |
| `synth/callqa_synth` | Synthetic calls for the demo and calibration: scripts with defects, word timing, speech-shaped audio, reference labels | `scenario.py`, `scenes/`, `timing.py`, `voice.py`, `dataset.py` |
| `api/callqa_api` | FastAPI over SQLite, review actions, audit trail, seed and calibrate commands | `app.py`, `routes/`, `store/`, `services/` |
| `web/` | The QA studio: overview, calls, call review, calibration, rubric | `src/routes/`, `src/lib/`, `src/messages/`, `src/styles/tokens.css` |

Dependencies point one way: `shared` <- `ingest` <- `engine` <- `synth` <- `api`. The engine never imports the API,
and nothing in the engine knows about SQLite.

## Data flow, stage by stage

1. **Decode.** `load_audio` reads WAV or MP3 through libsndfile into float32 `(channels, frames)`. Anything else, or
   more than two channels, is a typed `IngestError`
2. **Check the layout.** `detect_layout` trusts nothing: two channels whose samples correlate at 0.98 or more are the
   same mix written twice (`DUPLICATED_MONO`) and lose speaker identity; a leg below -60 dBFS lowers confidence
3. **Find speech.** On stereo, `detect_two_party_speech` runs an energy VAD per leg with an adaptive noise floor (a
   low percentile of the leg's own frame levels), hysteresis between onset and offset thresholds, gap bridging and
   padding. A frame 20 dB quieter than the other leg while the other leg is speaking is bleed, not speech. Mono
   files get one VAD pass and every region is marked `UNKNOWN` speaker with confidence 0.6
4. **Recognise.** The `AsrEngine` port takes one channel and its regions. `FasterWhisperAsr` resamples to 16 kHz and
   transcribes only VAD regions (chunks of at most 25 s) with `language="id"`, word timestamps and
   `condition_on_previous_text=False`, and drops segments the model itself marks as non-speech with low log
   probability. A segment where the model looped on one word or phrase (more than 20 repeats of a word, which
   leaves room for a card number read digit by digit, or more than 4 to 6 of a two- to four-word phrase) keeps the first occurrence and a
   confidence of 0.3 (`asr/loops.py`). `FixtureAsr` plays back the timed script of a synthetic call and is what
   tests and the demo use
5. **Redact.** `redact()` numbers the lines, finds digit runs in Indonesian speech (`nol delapan satu dua`, `dua
   puluh tiga`, `0812 tiga empat`), joins a number read across two segments of the same speaker, labels it from
   context and structure, replaces it with a typed placeholder such as `[NIK]`, and maps it to a padded audio span
   from the word timestamps
6. **Mask the audio.** `mask_with_tone` replaces each span with a 1 kHz tone on every channel; samples outside the
   spans are untouched
7. **Score.** `RubricEngine.score` runs every rubric item through its rule over the redacted lines and the speech
   regions measured in step 3 (before the tone), and summarises a weighted score with critical items
8. **Store.** `save_call` writes the masked MP3 and the rows in one transaction and appends `call.scored` to the
   audit log

## Key decisions

### Privacy by construction, not by policy

The raw recogniser output is a different type (`AsrSegment`) from what storage accepts (`TranscriptLine` inside
`ProcessedCall`), and only `redact()` converts one into the other. `Pipeline.process` keeps raw segments local and
returns only redacted data, so the storage layer cannot write a raw number even by mistake. Redacted spans store
the kind, the line and the time, never the value. Tests generate the same synthetic calls the seed used and scan
the SQLite files byte by byte for every spoken number (`api/tests/test_privacy_and_tools.py`), and check that the
masked audio holds only the tone inside each span (`synth/tests/test_end_to_end.py`).

### Checksums label numbers, they do not gate redaction

A NIK (national ID) and many card numbers are both 16 digits, and a recogniser that mishears one digit of a card
breaks its Luhn checksum. If the Luhn check decided whether to redact, exactly the numbers the recogniser got nearly
right would leak. So `classify()` uses the nearest keyword before the run (in the line or in the agent's question
just before it) and then structure (NIK layout, Luhn, mobile prefix) only to choose a label; every run of eight or
more digits is redacted whatever its label, and shorter runs are redacted when the context names an OTP, PIN,
card, ID, phone or account. A misheard card is stored as `[CARD]` with `checksum: false`.

### Phrase rules that understand Indonesian, without a global stemmer

Rubric phrases are matched on canonical tokens: informal forms (`gak`, `nggak` to `tidak`; `udah` to `sudah`),
joined spellings (`terimakasih`), fillers dropped, and `-nya` clitics joined. Patterns allow alternatives
(`selamat pagi|siang|sore|malam`), opt-in prefixes (`kartu*`), any-word slots (`saya _ dari`), synonym groups
(`@terima_kasih`) and a bounded gap between words. Stemming is per word and opt-in, because a stemmer folds
`dijamin` (guaranteed, a misleading promise) and `jaminan` (collateral) into one root. A negator up to two words
before a match (`tidak dijamin`) turns a forbidden phrase into a disclosure; the negated match is kept as evidence.

### Timing and order judged on the match that counts

Each required item is judged on an anchor: its last match when it belongs at the end of the call (`in_last_seconds`),
else its first. Ordering compares anchors, and a reference that fails its own timing sets no order. This matters in
Indonesian contact centres, where the opening (`terima kasih telah menghubungi`) uses the same words as the closing:
without anchors, every disclosure after the greeting would be "after the closing".

### Speaker from the channel, and honesty on mono

Stereo legs give speaker separation without a diarisation model. On mono the engine still scores phrases but marks
them lower confidence, sends forbidden phrases to a reviewer (a customer may be quoting what they were told), and
does not score talk ratio, interruptions or sentiment rather than guess who spoke.

### LLM verdicts count only with verified quotes

`llm_judgement` items go through a `Judge` port that receives only redacted lines with ids, speakers and timestamps
and must answer with quotes. `verify_verdict` checks every quote: the cited line exists, the words appear in it on
canonical tokens, the line belongs to the speaker the item is about, and the quote's time falls inside the line. Any
failure, or an `unsure` answer, sends the item to the review queue instead of counting. The OpenAI-compatible
adapter turns transport errors and malformed answers into `unsure`. The deterministic `KeywordJudge` stands in for
a model in tests and the demo; the demo turns on its `misquote_every` option so the verification path is visible.

### Calibration per item, with Cohen's kappa

Raw agreement flatters items that nearly every call passes, so `calibrate()` reports Cohen's kappa per rubric item
with raw agreement and confusion counts beside it, kappa on the call outcome, and quadratic weighted kappa on score
bands. An item earns automatic scoring at kappa 0.8, is suggested from 0.6, and stays manual below that; with fewer
than 10 decided pairs or a single label on both sides, kappa is reported as undefined. Calls the engine defers to a
reviewer are counted apart. The human labels in this prototype are synthetic (see `docs/status.md`).

### Reviewer overrides never overwrite the engine

An override stores the reviewer's decision in `status` and keeps the engine's in `auto_status`; the override history
and the audit log are append-only, enforced by SQLite triggers, so a later edit or delete fails. A call is rescored
with the same weighted rule the engine uses. A review can be completed only when no item still needs a decision,
and a completed review must be reopened (an audited action) before anything changes.

### One process per concern, small enough for a laptop

SQLite in WAL mode with one connection per request, MP3 at the telephone sample rate (about 30 kbps for two
legs) and peaks computed once at ingest keep the demo light: 160 calls (4.9 hours of synthetic audio) seed in about
three minutes on a laptop CPU, with no GPU. A production deployment would move to PostgreSQL and object storage and
put the pipeline on workers; the store and port boundaries are where that change would happen.
