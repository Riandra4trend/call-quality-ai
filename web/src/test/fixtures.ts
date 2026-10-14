import type { TEvidence, TItemResult, TLine } from "#/lib/api/types";
import {
	CATEGORY,
	EVIDENCE_NOTE,
	ITEM_STATUS,
	ITEM_TYPE,
	PII_KIND,
	SPEAKER,
} from "#/shared/domain";
import { REASON } from "#/shared/reasons";

export const AGENT_LINE: TLine = {
	id: "L001",
	speaker: SPEAKER.AGENT,
	start_s: 38.2,
	end_s: 44,
	text: "Boleh Ibu sebutkan kode OTP yang masuk?",
	confidence: 0.92,
	redactions: [],
};

export const CUSTOMER_LINE: TLine = {
	id: "L002",
	speaker: SPEAKER.CUSTOMER,
	start_s: 44.4,
	end_s: 47,
	text: "Kodenya [OTP].",
	confidence: 0.41,
	redactions: [{ kind: PII_KIND.OTP, start: 8, end: 13, checksum: null }],
};

export const QUOTED: [number, number] = [10, 27];

export const VIOLATION: TEvidence = {
	start_s: AGENT_LINE.start_s,
	end_s: AGENT_LINE.end_s,
	note: EVIDENCE_NOTE.VIOLATION,
	line_id: AGENT_LINE.id,
	speaker: SPEAKER.AGENT,
	quote: AGENT_LINE.text,
	highlight: QUOTED,
};

export const otpItem = (overrides: Partial<TItemResult> = {}): TItemResult => ({
	item_id: "no-otp-request",
	title: "Never asks for an OTP or PIN",
	category: CATEGORY.COMPLIANCE,
	item_type: ITEM_TYPE.FORBIDDEN_PHRASE,
	weight: 12,
	critical: true,
	status: ITEM_STATUS.FAIL,
	auto_status: ITEM_STATUS.FAIL,
	reason: REASON.SAID,
	confidence: 1,
	evidence: [VIOLATION],
	measured: {},
	problems: [],
	override: null,
	...overrides,
});

export const greetingItem = (overrides: Partial<TItemResult> = {}): TItemResult => ({
	...otpItem(),
	item_id: "greeting",
	title: "Greeting within 15 seconds",
	category: CATEGORY.COMPLIANCE,
	item_type: ITEM_TYPE.REQUIRED_PHRASE,
	weight: 5,
	critical: false,
	status: ITEM_STATUS.PASS,
	auto_status: ITEM_STATUS.PASS,
	reason: REASON.FOUND,
	evidence: [],
	...overrides,
});
