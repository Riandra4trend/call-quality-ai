import {
	CALL_TYPE,
	CATEGORY,
	DIRECTION,
	ITEM_STATUS,
	ITEM_TYPE,
	LAYOUT,
	OUTCOME,
	PII_KIND,
	REVIEW_STATE,
	SPEAKER,
} from "#/shared/domain";

export const STATUS_EN = {
	ITEM: {
		[ITEM_STATUS.PASS]: "Pass",
		[ITEM_STATUS.FAIL]: "Fail",
		[ITEM_STATUS.NEEDS_REVIEW]: "Needs review",
		[ITEM_STATUS.NOT_APPLICABLE]: "Not applicable",
	},
	OUTCOME: {
		[OUTCOME.PASS]: "Pass",
		[OUTCOME.FAIL]: "Fail",
	},
	CRITICAL: "Critical",
	REVIEW: {
		[REVIEW_STATE.AUTO]: "Auto-scored",
		[REVIEW_STATE.PENDING]: "Needs review",
		[REVIEW_STATE.REVIEWED]: "Reviewed",
	},
	LAYOUT: {
		[LAYOUT.STEREO]: "Stereo",
		[LAYOUT.DUPLICATED_MONO]: "Dual mono",
		[LAYOUT.MONO]: "Mono",
	},
	LAYOUT_LONG: {
		[LAYOUT.STEREO]: "Stereo, agent and customer on separate channels",
		[LAYOUT.DUPLICATED_MONO]: "Same mix on both channels, speakers unknown",
		[LAYOUT.MONO]: "Mono, speakers unknown",
	},
	SPEAKER: {
		[SPEAKER.AGENT]: "Agent",
		[SPEAKER.CUSTOMER]: "Customer",
		[SPEAKER.UNKNOWN]: "Speaker unknown",
	},
	PII: {
		[PII_KIND.NIK]: "NIK",
		[PII_KIND.CARD]: "Card number",
		[PII_KIND.PHONE]: "Phone",
		[PII_KIND.ACCOUNT]: "Account",
		[PII_KIND.OTP]: "OTP or PIN",
		[PII_KIND.NUMBER]: "Number",
	},
	CHECKSUM_FAILED: "Checksum failed, redacted anyway",
	CALL_TYPE: {
		[CALL_TYPE.CARD_BILLING]: "Card bill query",
		[CALL_TYPE.CARD_BLOCK]: "Lost card block",
		[CALL_TYPE.MOBILE_BANKING]: "Mobile banking access",
		[CALL_TYPE.CLAIM_STATUS]: "Insurance claim status",
		[CALL_TYPE.LOAN_OFFER]: "Personal loan offer",
		[CALL_TYPE.UNIT_LINK_OFFER]: "Unit-linked insurance offer",
		[CALL_TYPE.COLLECTION]: "Collection reminder",
	},
	DIRECTION: {
		[DIRECTION.INBOUND]: "Inbound",
		[DIRECTION.OUTBOUND]: "Outbound",
	},
	CATEGORY: {
		[CATEGORY.COMPLIANCE]: "Compliance",
		[CATEGORY.SERVICE]: "Service",
		[CATEGORY.CONVERSATION]: "Conversation",
	},
	ITEM_TYPE: {
		[ITEM_TYPE.REQUIRED_PHRASE]: "Required phrase",
		[ITEM_TYPE.FORBIDDEN_PHRASE]: "Forbidden phrase",
		[ITEM_TYPE.DEAD_AIR]: "Dead air",
		[ITEM_TYPE.TALK_RATIO]: "Talk ratio",
		[ITEM_TYPE.INTERRUPTIONS]: "Interruptions",
		[ITEM_TYPE.SENTIMENT]: "Sentiment trend",
		[ITEM_TYPE.LLM_JUDGEMENT]: "LLM judgement",
	},
} as const;
