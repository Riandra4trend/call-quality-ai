export const APP_VERSION = __APP_VERSION__;
export const SERVICE_NAME = "web";

export const ROUTE = {
	OVERVIEW: "/",
	CALLS: "/calls",
	CALL: "/calls/$callId",
	CALIBRATION: "/calibration",
	RUBRIC: "/rubric",
} as const;

export const STORAGE_KEY = {
	LOCALE: "callqa.locale",
	REVIEWER: "callqa.reviewer",
} as const;

export const SEARCH_PARAM = {
	Q: "q",
	OUTCOME: "outcome",
	REVIEW: "review",
	TEAM: "team",
	TYPE: "type",
	SORT: "sort",
	ORDER: "order",
	PAGE: "page",
	AT: "t",
} as const;
