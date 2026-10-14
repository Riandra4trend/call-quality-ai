export const ITEM_STATUS = {
	PASS: "pass",
	FAIL: "fail",
	NEEDS_REVIEW: "needs_review",
	NOT_APPLICABLE: "not_applicable",
} as const;
export type TItemStatus = (typeof ITEM_STATUS)[keyof typeof ITEM_STATUS];

export const DECISION = {
	PASS: ITEM_STATUS.PASS,
	FAIL: ITEM_STATUS.FAIL,
	NOT_APPLICABLE: ITEM_STATUS.NOT_APPLICABLE,
} as const;
export type TDecision = (typeof DECISION)[keyof typeof DECISION];

export const OUTCOME = { PASS: "pass", FAIL: "fail" } as const;
export type TOutcome = (typeof OUTCOME)[keyof typeof OUTCOME];

export const OUTCOME_FILTER = { PASS: "pass", FAIL: "fail", CRITICAL: "critical" } as const;
export type TOutcomeFilter = (typeof OUTCOME_FILTER)[keyof typeof OUTCOME_FILTER];

export const REVIEW_STATE = { AUTO: "auto", PENDING: "pending", REVIEWED: "reviewed" } as const;
export type TReviewState = (typeof REVIEW_STATE)[keyof typeof REVIEW_STATE];

export const SPEAKER = { AGENT: "agent", CUSTOMER: "customer", UNKNOWN: "unknown" } as const;
export type TSpeaker = (typeof SPEAKER)[keyof typeof SPEAKER];

export const LAYOUT = {
	STEREO: "stereo",
	DUPLICATED_MONO: "duplicated_mono",
	MONO: "mono",
} as const;
export type TLayout = (typeof LAYOUT)[keyof typeof LAYOUT];

export const CATEGORY = {
	COMPLIANCE: "compliance",
	SERVICE: "service",
	CONVERSATION: "conversation",
} as const;
export type TCategory = (typeof CATEGORY)[keyof typeof CATEGORY];

export const PII_KIND = {
	NIK: "nik",
	CARD: "card",
	PHONE: "phone",
	ACCOUNT: "account",
	OTP: "otp",
	NUMBER: "number",
} as const;
export type TPiiKind = (typeof PII_KIND)[keyof typeof PII_KIND];

export const EVIDENCE_NOTE = {
	MATCH: "match",
	NEGATED: "negated",
	VIOLATION: "violation",
	REFERENCE: "reference",
	SILENCE: "silence",
	HOLD: "hold",
	INTERRUPTION: "interruption",
	LOWEST: "lowest",
	FINAL: "final",
	QUOTE: "quote",
	UNVERIFIED: "unverified",
} as const;
export type TEvidenceNote = (typeof EVIDENCE_NOTE)[keyof typeof EVIDENCE_NOTE];

export const CALL_TYPE = {
	CARD_BILLING: "card_billing",
	CARD_BLOCK: "card_block",
	MOBILE_BANKING: "mobile_banking",
	CLAIM_STATUS: "claim_status",
	LOAN_OFFER: "loan_offer",
	UNIT_LINK_OFFER: "unit_link_offer",
	COLLECTION: "collection",
} as const;
export type TCallType = (typeof CALL_TYPE)[keyof typeof CALL_TYPE];

export const TEAM = {
	CARDS: "Card services",
	INSURANCE: "Insurance care",
	TELESALES: "Telesales",
	COLLECTIONS: "Collections",
} as const;
export type TTeam = (typeof TEAM)[keyof typeof TEAM];

export const SORT_KEY = { STARTED_AT: "started_at", SCORE: "score", DURATION: "duration" } as const;
export type TSortKey = (typeof SORT_KEY)[keyof typeof SORT_KEY];

export const SORT_ORDER = { ASC: "asc", DESC: "desc" } as const;
export type TSortOrder = (typeof SORT_ORDER)[keyof typeof SORT_ORDER];

export const KAPPA_DECISION = {
	AUTOMATE: "automate",
	SUGGEST: "suggest",
	MANUAL: "manual",
	INSUFFICIENT: "insufficient",
} as const;
export type TKappaDecision = (typeof KAPPA_DECISION)[keyof typeof KAPPA_DECISION];

export const AUDIT_ACTION = {
	CALL_SCORED: "call.scored",
	ITEM_OVERRIDDEN: "item.overridden",
	REVIEW_COMPLETED: "review.completed",
	REVIEW_REOPENED: "review.reopened",
	AUDIO_PLAYED: "audio.played",
} as const;
export type TAuditAction = (typeof AUDIT_ACTION)[keyof typeof AUDIT_ACTION];

export const SYSTEM_ACTOR = "system";
export const REVIEWERS = ["Dewi Lestari", "Rizky Hidayat"] as const;
export const OVERRIDE_REASON_MIN = 10;
export const OVERRIDE_REASON_MAX = 500;
export const PAGE_SIZE = 25;

export const DIRECTION = { INBOUND: "inbound", OUTBOUND: "outbound" } as const;
export type TDirection = (typeof DIRECTION)[keyof typeof DIRECTION];

export const ITEM_TYPE = {
	REQUIRED_PHRASE: "required_phrase",
	FORBIDDEN_PHRASE: "forbidden_phrase",
	DEAD_AIR: "dead_air",
	TALK_RATIO: "talk_ratio",
	INTERRUPTIONS: "interruptions",
	SENTIMENT: "sentiment",
	LLM_JUDGEMENT: "llm_judgement",
} as const;
export type TItemType = (typeof ITEM_TYPE)[keyof typeof ITEM_TYPE];
