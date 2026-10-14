# Developer shortcuts. GNU make from the repository root (Git Bash on Windows). `make help` lists every target.
# Every target delegates to the npm script of the same purpose in the root package.json, so on a machine without
# make, `npm run <name>` is the equivalent (`make check` is `npm run check`, `make asr-model` is
# `npm run asr:model`).

.PHONY: help version setup lint lint-py lint-text lint-web format typecheck check test test-py test-web build ci \
	seed calibrate ingest api web preview screenshots openapi asr-setup asr-model asr-sample measure-vad compose-check

help: ## List the available targets
	@grep -E '^[a-zA-Z0-9_-]+:.*?## .*$$' $(MAKEFILE_LIST) | sort | awk 'BEGIN {FS = ":.*?## "}; {printf "  %-15s %s\n", $$1, $$2}'

version: ## Print the product version (root package.json)
	@npm run --silent version

setup: ## Install the Python workspace (uv, Python 3.12) and the web app
	npm run setup

lint: ## Ruff, the repository text rules and Biome
	npm run lint

lint-py: ## Ruff check and format check
	npm run lint:py

lint-text: ## No em or en dashes anywhere, no full stops ending Markdown list items
	npm run lint:text

lint-web: ## Biome check of the web app
	npm run lint:web

format: ## Format Python and TypeScript
	npm run format

typecheck: ## mypy strict and the TypeScript check
	npm run typecheck

check: ## Lint and typecheck, as the pre-push check
	npm run check

test: ## Every test suite: Python (shared, ingest, engine, synth, api) then the web app
	npm run test

test-py: ## Python tests, one process, no GPU, no network, no model files
	npm run test:py

test-web: ## Web tests (Vitest, two workers)
	npm run test:web

build: ## Production build of the web app (web/dist)
	npm run build

ci: ## What CI runs: check, every test suite, the build and the compose validation
	npm run ci

seed: ## Replace data/ with the synthetic demo set (160 calls) and a calibration run (120 calls)
	npm run seed

calibrate: ## Score the labelled synthetic sample again, after a rubric change
	npm run calibrate

ingest: ## Process one WAV or MP3 recording: make ingest ARGS="path.wav --transcript path.json"
	npm run ingest -- $(ARGS)

api: ## Run the review API on http://127.0.0.1:8000
	npm run api

web: ## Vite dev server on http://localhost:5173 (proxies /api to the API)
	npm run web

preview: ## Serve the production build on http://localhost:4173
	npm run preview

screenshots: ## Capture docs/screenshots from a running preview and API
	npm run screenshots

openapi: ## Write docs/openapi.json
	npm run openapi

asr-setup: ## Install the optional faster-whisper extra
	npm run asr:setup

asr-model: ## Download faster-whisper tiny (about 75 MB) into models/
	npm run asr:model

asr-sample: ## Run the real recogniser on the generated speech sample in models/
	npm run asr:sample

measure-vad: ## Count scripted utterances the stereo VAD finds on 40 generated calls
	npm run measure:vad

compose-check: ## Validate docker-compose.yml without starting anything
	npm run compose:check
