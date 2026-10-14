# Call Quality AI

Automatic quality assurance for contact-centre calls in Indonesian financial services (banks, insurers,
multifinance, outsourced contact centres). Every call is split into agent and customer legs, transcribed, redacted
before anything is stored, scored against a versioned YAML rubric with timestamped evidence, and reviewed in a web
app where a QA analyst hears the evidence and can override a result with a reason that lands in an append-only
audit trail. A calibration report compares the engine with human QA labels item by item (Cohen's kappa). It is a
prototype on synthetic data; `docs/status.md` says what is and is not validated.

| Path | What | Stack |
| --- | --- | --- |
| `shared/callqa_shared/` | Version, structured JSON logging with redaction, speakers and time spans | Python 3.12 |
| `ingest/callqa_ingest/` | WAV and MP3 decoding, resampling, channel layout detection, stereo split, energy VAD with bleed suppression, tone masking, waveform peaks | Python 3.12, NumPy, soundfile (libsndfile) |
| `engine/callqa_engine/` | ASR adapters (fixture fake, faster-whisper), Indonesian normalisation and phrase patterns, PII detection and redaction, rubric schema and rules, conversation metrics, lexicon sentiment, LLM judge adapters with quote verification, Cohen's kappa, the pipeline | Python 3.12, Pydantic, PyYAML, httpx |
| `synth/callqa_synth/` | Fictional Indonesian call scripts with scripted defects, word timing, speech-shaped audio, reference QA labels | Python 3.12, NumPy |
| `api/callqa_api/` | FastAPI over SQLite: calls, review actions, audit trail, overview, calibration; the seed, calibrate and ingest commands | FastAPI, Uvicorn, SQLite |
| `web/` | QA studio: overview, call list, call review (waveform, transcript, scorecard, override), calibration, rubric | React 19, TypeScript, Vite, TanStack Router and Query, ts-pattern, ts-belt, Vitest, Biome, Playwright |
| `rubrics/` | The demo rubric and the stand-in judge's marker phrases | YAML |
| `scripts/` | Text rules check, ASR model download, the real-ASR sample run | Python |
| `docs/` | Architecture, design system, API, status, screenshots | Markdown |

## Read this before you write

| Before | Read |
| --- | --- |
| Any `.ts` or `.tsx`, including a one-line change | `C:/Users/riand/Project/AI/standard/.claude/skills/ts-conventions/SKILL.md`, the full ruleset, summarised below |
| A change to redaction, storage or logging | `docs/architecture.md` (Privacy by construction) and `engine/callqa_engine/redaction/` |
| A rubric change | `engine/callqa_engine/text/phrases.py` (pattern syntax), `engine/callqa_engine/rubric/schema.py`; bump the rubric `version` and rerun `npm run calibrate` |
| An endpoint or an error code | `docs/api.md`, then `api/callqa_api/errors.py` and `api/callqa_api/messages.py` |
| Colours, type, spacing or a new component | `docs/design-system.md` and `web/src/styles/tokens.css` |
| User-facing copy | `web/src/messages/<feature>/en.ts` and `id.ts` (both, or the parity test fails); API copy in `api/callqa_api/messages.py` |

## Privacy rules of this product

- Redaction happens inside the pipeline, before storage: `Pipeline.process` returns `ProcessedCall`, which has no field that can carry a raw transcript, and `store/writer.py` only accepts that type
- Checksums (Luhn, the NIK layout) label a number; they never decide whether it is redacted. Every run of eight or more digits is masked, and shorter runs are masked when the context names an OTP, PIN, card, ID, phone or account
- The audio tone covers every channel over each redacted span, so a number cannot survive as echo on the other leg
- Fixture transcripts hold the unredacted script of a synthetic call; they live in memory during seeding and are never written to `data/`
- Logs carry ids, codes and measures, never transcript text; `callqa_shared.logs` masks text and personal keys and scrubs long digit runs as a safety net
- The LLM judge only ever receives redacted lines, and its quotes are verified against those lines before a verdict counts

## TypeScript rules (from the standard)

- Components are `const X: FC<TProps> = (props): ReactElement =>`, props read as `props.x`, never destructured in the parameter list
- Arrow functions only; every function declares its return type
- No plain strings: copy lives in `web/src/messages/<feature>/` as `SCREAMING_SNAKE` `as const` objects in English and Bahasa Indonesia; domain keys, API paths and query keys live in `web/src/shared/`
- `T` prefix for types, `I` for interfaces, `E` for enums and error classes (`EApiError`)
- `ts-pattern` instead of `if`/`else` chains, `switch` and nested ternaries; `@mobily/ts-belt` (`A`, `D`, `G`) instead of native array and object methods
- Files stay under 200 lines; logic lives in `_hooks/` and `lib/`, components render
- No comments in TypeScript; Biome formats and lints
- Log through `web/src/lib/logger.ts`, never `console` directly

## Python rules

- Type hints everywhere (`mypy --strict` passes), Pydantic at boundaries, small modules, `ruff` clean, pytest
- No `print` in application code: log through `logging`, configured by `callqa_shared.logs`, with values in `extra=` fields
- Expected failures are typed errors (`api/callqa_api/errors.py`, `ingest/callqa_ingest/errors.py`, `RubricError`), mapped once at the HTTP boundary to `{"error": {"code", "message", "details", "request_id"}}`; a client never receives exception text
- API copy lives in `api/callqa_api/messages.py`
- External providers sit behind adapters with deterministic fakes: `FixtureAsr` for recognition, `KeywordJudge` for judgement. Tests never need a model file, a GPU, a network or an API key

## Logging and version

- One JSON object per line with `ts`, `level`, `service`, `version`, `env`, `logger`, `msg`, the request id when one is bound, then the fields (`shared/callqa_shared/logs.py`, `web/src/lib/logger.ts`)
- The root `package.json` holds the single product version; Python reads it through `callqa_shared.version`, the web build through Vite's `define`. The API and the web app serve it at `GET /health`
- Every change bumps that version in the same commit: patch for a fix, chore or docs change, minor for a feature, major for a breaking change

## Data must be synthetic and labelled

Every agent, customer, company and number in fixtures and in the demo is fictional: the brand is the invented
Kenari group, national IDs use the unassigned regency code 99, cards use the 400000 test prefix and phones the
0812 0000 0xxx block. The web app labels its data as synthetic. No real company is presented as a customer, and no
measured figure is quoted without its synthetic conditions.

## No em dashes

The em dash (U+2014) and the en dash (U+2013) are not used anywhere in this repository: not in code, comments, docs,
UI copy, test names or fixtures. Rewrite the sentence with a comma, a colon, a semicolon, parentheses or a full
stop. `scripts/check_text.py` enforces it as part of `npm run lint`.

## List items do not end with a full stop

A bullet or a numbered item carries no closing full stop, even when it is a full sentence. An item made of several
sentences keeps the full stops between them and drops only the last one. The same script enforces it for Markdown.

## Commands

Every command is reachable through `make` (`make help`), and each target delegates to the npm script of the same
purpose in the root `package.json`. On Windows without make, use `npm run <name>`: `setup`, `lint`, `typecheck`,
`check`, `test`, `build`, `ci`, `seed`, `calibrate`, `ingest`, `api`, `web`, `preview`, `screenshots`, `openapi`,
`asr:setup`, `asr:model`, `asr:sample`, `measure:vad`, `compose:check`. Tests run offline once dependencies are
installed; keep test runs to two workers (`vitest --maxWorkers=2`, no pytest-xdist).

## Commits and pull requests

Branch off `main`, keep the branch short-lived, and squash-merge once CI is green. Fill
`.github/PULL_REQUEST_TEMPLATE.md` section by section and review with `.github/PULL_REQUEST_REVIEW_TEMPLATE.md`.
Commits are authored by the account that owns the work, and commits and pull requests carry no AI attribution of
any kind.

## Where these rules live

This file is the single source of truth for agent instructions and is vendor-neutral. `CLAUDE.md` is a one-line
stub that imports it (`@AGENTS.md`). Edit this file, never the stub.
