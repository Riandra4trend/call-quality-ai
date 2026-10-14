# API

The review API is FastAPI over SQLite (`api/callqa_api/`). `npm run openapi` writes the full OpenAPI document to
`docs/openapi.json`. Every response carries an `X-Request-ID` header; a request may send its own alphanumeric id.

## Endpoints

| Method and path | What it returns or does |
| --- | --- |
| `GET /health` | `{"status": "ok", "service": "api", "version", "calls", "rubric"}` |
| `GET /api/calls` | A page of scored calls. Query: `q` (reference, agent or id), `outcome` (`pass`, `fail`, `critical`), `review_state` (`auto`, `pending`, `reviewed`), `team`, `agent_id`, `call_type`, `sort` (`started_at`, `score`, `duration`), `order` (`asc`, `desc`), `page`, `page_size` (at most 100) |
| `GET /api/calls/{id}` | One call: redacted lines with redaction marks, item results with evidence and the latest override, conversation metrics, sentiment trajectory, redacted spans, layout, engines, rubric id and version |
| `GET /api/calls/{id}/audio` | The redacted recording as MP3, with HTTP range support so the player can seek |
| `GET /api/calls/{id}/waveform` | Peak envelopes per lane (agent and customer, or one unknown lane on mono) computed from the redacted audio |
| `GET /api/calls/{id}/audit` | The call's audit trail, oldest first |
| `POST /api/calls/{id}/items/{item_id}/override` | Body `{"status": "pass" or "fail" or "not_applicable", "reason": 10 to 500 characters}`. Keeps the engine's result as `auto_status`, rescores the call, appends to the override history and the audit log |
| `POST /api/calls/{id}/review` | Body `{"reopen": false}` completes the review (every pending item must be decided first); `{"reopen": true}` reopens it |
| `POST /api/calls/{id}/playback` | Body `{"position_s": 12.3}`; records that the reviewer played the recording |
| `GET /api/overview` | Totals, score histogram, fail rate per rubric item, agents, daily averages, redactions by kind, layouts, calls needing attention |
| `GET /api/calibration` | The latest calibration report: per item kappa, raw agreement, counts and decision; call outcome kappa; weighted kappa on score bands |
| `GET /api/rubric` | The active rubric as loaded and validated |

Write endpoints need an `X-Reviewer` header naming the reviewer. In the prototype the header is trusted; a
production deployment takes the reviewer from the identity provider instead.

## Errors

Every failure is `{"error": {"code", "message", "details", "request_id"}}`. `message` comes from
`api/callqa_api/messages.py`; a client never receives exception text.

| Status | Code | When |
| --- | --- | --- |
| 401 | `reviewer_required` | A write without an `X-Reviewer` header |
| 404 | `call_not_found`, `item_not_found`, `audio_missing`, `no_calibration` | The resource does not exist |
| 409 | `same_status` | An override to the result the item already has |
| 409 | `items_pending` | Completing a review while an item still needs a decision; `details.items` lists them |
| 409 | `already_reviewed`, `not_reviewed` | Changing a completed review, or reopening one that is not complete |
| 422 | `validation_error` | Invalid query or body; `details` lists `{loc, msg}` per field |
| 500 | `internal_error` | Anything unexpected; the cause is logged under the request id |
