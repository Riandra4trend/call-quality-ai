-- Call Quality AI storage. Only redacted data reaches these tables: lines hold placeholders such as [NIK],
-- redacted_spans hold times and kinds but never values, and the audio file a call points to is the masked one.
-- The audit log and the override history are append-only, enforced by triggers.

CREATE TABLE IF NOT EXISTS calls (
    id TEXT PRIMARY KEY,
    reference TEXT NOT NULL,
    call_type TEXT NOT NULL,
    direction TEXT NOT NULL,
    agent_id TEXT NOT NULL,
    agent_name TEXT NOT NULL,
    team TEXT NOT NULL,
    started_at TEXT NOT NULL,
    duration_s REAL NOT NULL,
    layout TEXT NOT NULL,
    layout_confidence REAL NOT NULL,
    layout_notes TEXT NOT NULL,
    asr_engine TEXT NOT NULL,
    judge_engine TEXT,
    rubric_id TEXT NOT NULL,
    rubric_version INTEGER NOT NULL,
    pass_score REAL NOT NULL,
    auto_score REAL,
    score REAL,
    auto_outcome TEXT NOT NULL,
    outcome TEXT NOT NULL,
    critical_failed INTEGER NOT NULL,
    needs_review INTEGER NOT NULL,
    review_state TEXT NOT NULL,
    redaction_count INTEGER NOT NULL,
    audio_file TEXT NOT NULL,
    metrics TEXT NOT NULL,
    sentiment TEXT,
    peaks TEXT NOT NULL,
    processed_at TEXT NOT NULL
);

CREATE INDEX IF NOT EXISTS calls_started_at ON calls (started_at);
CREATE INDEX IF NOT EXISTS calls_agent ON calls (agent_id);
CREATE INDEX IF NOT EXISTS calls_review_state ON calls (review_state);

CREATE TABLE IF NOT EXISTS lines (
    call_id TEXT NOT NULL REFERENCES calls (id) ON DELETE CASCADE,
    id TEXT NOT NULL,
    position INTEGER NOT NULL,
    speaker TEXT NOT NULL,
    start_s REAL NOT NULL,
    end_s REAL NOT NULL,
    text TEXT NOT NULL,
    confidence REAL NOT NULL,
    redactions TEXT NOT NULL,
    PRIMARY KEY (call_id, id)
);

CREATE TABLE IF NOT EXISTS redacted_spans (
    call_id TEXT NOT NULL REFERENCES calls (id) ON DELETE CASCADE,
    kind TEXT NOT NULL,
    line_id TEXT NOT NULL,
    start_s REAL NOT NULL,
    end_s REAL NOT NULL
);

CREATE TABLE IF NOT EXISTS speech_regions (
    call_id TEXT NOT NULL REFERENCES calls (id) ON DELETE CASCADE,
    speaker TEXT NOT NULL,
    start_s REAL NOT NULL,
    end_s REAL NOT NULL
);

CREATE TABLE IF NOT EXISTS item_results (
    call_id TEXT NOT NULL REFERENCES calls (id) ON DELETE CASCADE,
    item_id TEXT NOT NULL,
    position INTEGER NOT NULL,
    title TEXT NOT NULL,
    category TEXT NOT NULL,
    item_type TEXT NOT NULL,
    weight REAL NOT NULL,
    critical INTEGER NOT NULL,
    auto_status TEXT NOT NULL,
    status TEXT NOT NULL,
    reason TEXT NOT NULL,
    confidence REAL NOT NULL,
    evidence TEXT NOT NULL,
    measured TEXT NOT NULL,
    problems TEXT NOT NULL,
    PRIMARY KEY (call_id, item_id)
);

CREATE TABLE IF NOT EXISTS overrides (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    call_id TEXT NOT NULL REFERENCES calls (id),
    item_id TEXT NOT NULL,
    from_status TEXT NOT NULL,
    to_status TEXT NOT NULL,
    reason TEXT NOT NULL,
    reviewer TEXT NOT NULL,
    created_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS audit_log (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    call_id TEXT,
    action TEXT NOT NULL,
    actor TEXT NOT NULL,
    detail TEXT NOT NULL,
    created_at TEXT NOT NULL
);

CREATE INDEX IF NOT EXISTS audit_call ON audit_log (call_id);

CREATE TRIGGER IF NOT EXISTS audit_log_no_update BEFORE UPDATE ON audit_log
BEGIN
    SELECT RAISE(ABORT, 'audit log is append-only');
END;

CREATE TRIGGER IF NOT EXISTS audit_log_no_delete BEFORE DELETE ON audit_log
BEGIN
    SELECT RAISE(ABORT, 'audit log is append-only');
END;

CREATE TRIGGER IF NOT EXISTS overrides_no_update BEFORE UPDATE ON overrides
BEGIN
    SELECT RAISE(ABORT, 'override history is append-only');
END;

CREATE TRIGGER IF NOT EXISTS overrides_no_delete BEFORE DELETE ON overrides
BEGIN
    SELECT RAISE(ABORT, 'override history is append-only');
END;

CREATE TABLE IF NOT EXISTS calibration_runs (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    created_at TEXT NOT NULL,
    rubric_id TEXT NOT NULL,
    rubric_version INTEGER NOT NULL,
    calls INTEGER NOT NULL,
    report TEXT NOT NULL
);
