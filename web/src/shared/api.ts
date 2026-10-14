export const API_PATH = {
	HEALTH: "/health",
	CALLS: "/api/calls",
	OVERVIEW: "/api/overview",
	CALIBRATION: "/api/calibration",
	RUBRIC: "/api/rubric",
} as const;

export const callPath = (id: string): string => `${API_PATH.CALLS}/${encodeURIComponent(id)}`;
export const audioPath = (id: string): string => `${callPath(id)}/audio`;
export const waveformPath = (id: string): string => `${callPath(id)}/waveform`;
export const auditPath = (id: string): string => `${callPath(id)}/audit`;
export const reviewPath = (id: string): string => `${callPath(id)}/review`;
export const playbackPath = (id: string): string => `${callPath(id)}/playback`;
export const overridePath = (id: string, itemId: string): string =>
	`${callPath(id)}/items/${encodeURIComponent(itemId)}/override`;

export const HTTP_METHOD = { GET: "GET", POST: "POST" } as const;
export const JSON_TYPE = "application/json";
export const HEADER = {
	CONTENT_TYPE: "Content-Type",
	REQUEST_ID: "X-Request-ID",
	REVIEWER: "X-Reviewer",
} as const;

export const API_ERROR_CODE = {
	NETWORK: "network",
	UNKNOWN: "unknown",
	VALIDATION_ERROR: "validation_error",
	REVIEWER_REQUIRED: "reviewer_required",
	CALL_NOT_FOUND: "call_not_found",
	ITEM_NOT_FOUND: "item_not_found",
	AUDIO_MISSING: "audio_missing",
	SAME_STATUS: "same_status",
	ITEMS_PENDING: "items_pending",
	ALREADY_REVIEWED: "already_reviewed",
	NOT_REVIEWED: "not_reviewed",
	NO_CALIBRATION: "no_calibration",
	INTERNAL_ERROR: "internal_error",
} as const;
export type TApiErrorCode = (typeof API_ERROR_CODE)[keyof typeof API_ERROR_CODE];

export const QUERY_KEY = {
	CALLS: "calls",
	CALL: "call",
	WAVEFORM: "waveform",
	AUDIT: "audit",
	OVERVIEW: "overview",
	CALIBRATION: "calibration",
	RUBRIC: "rubric",
	HEALTH: "health",
} as const;
