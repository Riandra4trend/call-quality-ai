export const REASON = {
	FOUND: "found",
	MISSING: "missing",
	LATE: "late",
	TOO_EARLY: "too_early",
	OUT_OF_ORDER: "out_of_order",
	NOT_SAID: "not_said",
	SAID: "said",
	SPEAKER_UNKNOWN: "speaker_unknown",
	WITHIN_LIMIT: "within_limit",
	DEAD_AIR: "dead_air",
	BALANCED: "balanced",
	AGENT_DOMINATES: "agent_dominates",
	AGENT_TOO_QUIET: "agent_too_quiet",
	TOO_MANY_INTERRUPTIONS: "too_many_interruptions",
	SENTIMENT_HELD: "sentiment_held",
	SENTIMENT_DROPPED: "sentiment_dropped",
	SENTIMENT_ENDED_LOW: "sentiment_ended_low",
	TOO_FEW_LINES: "too_few_lines",
	JUDGE_PASS: "judge_pass",
	JUDGE_FAIL: "judge_fail",
	JUDGE_UNSURE: "judge_unsure",
	UNVERIFIED_QUOTE: "unverified_quote",
	JUDGE_DISABLED: "judge_disabled",
	MONO_RECORDING: "mono_recording",
	NOT_FOR_CALL_TYPE: "not_for_call_type",
} as const;
export type TReason = (typeof REASON)[keyof typeof REASON];

export const PROBLEM = {
	TOO_FEW_QUOTES: "too_few_quotes",
	UNKNOWN_LINE: "unknown_line",
	QUOTE_NOT_IN_LINE: "quote_not_in_line",
	WRONG_SPEAKER: "wrong_speaker",
	TIMESTAMP_MISMATCH: "timestamp_mismatch",
} as const;
export type TProblem = (typeof PROBLEM)[keyof typeof PROBLEM];

export const KAPPA_BAND = {
	UNDEFINED: "undefined",
	POOR: "poor",
	SLIGHT: "slight",
	FAIR: "fair",
	MODERATE: "moderate",
	SUBSTANTIAL: "substantial",
	ALMOST_PERFECT: "almost_perfect",
} as const;
export type TKappaBand = (typeof KAPPA_BAND)[keyof typeof KAPPA_BAND];

export const MEASURE = {
	AT_S: "at_s",
	LONGEST_S: "longest_s",
	DEAD_AIR_COUNT: "dead_air_count",
	HOLDS: "holds",
	AGENT_SHARE: "agent_share",
	COUNT: "count",
	VIOLATIONS: "violations",
	START: "start",
	END: "end",
	CHANGE: "change",
	LOWEST: "lowest",
} as const;
export type TMeasure = (typeof MEASURE)[keyof typeof MEASURE];

export const LAYOUT_NOTE = {
	DUPLICATED_CHANNELS: "duplicated_channels",
	SILENT_AGENT_CHANNEL: "silent_agent_channel",
	SILENT_CUSTOMER_CHANNEL: "silent_customer_channel",
} as const;
export type TLayoutNote = (typeof LAYOUT_NOTE)[keyof typeof LAYOUT_NOTE];
