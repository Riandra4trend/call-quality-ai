import { match } from "ts-pattern";
import {
	ITEM_STATUS,
	KAPPA_DECISION,
	OUTCOME,
	REVIEW_STATE,
	type TItemStatus,
	type TKappaDecision,
	type TOutcome,
	type TReviewState,
} from "#/shared/domain";

export const TONE = {
	PASS: "pass",
	FLAG: "flag",
	ATTENTION: "attention",
	NEUTRAL: "neutral",
	PRIMARY: "primary",
} as const;
export type TTone = (typeof TONE)[keyof typeof TONE];

export const itemTone = (status: TItemStatus): TTone =>
	match(status)
		.with(ITEM_STATUS.PASS, (): TTone => TONE.PASS)
		.with(ITEM_STATUS.FAIL, (): TTone => TONE.FLAG)
		.with(ITEM_STATUS.NEEDS_REVIEW, (): TTone => TONE.ATTENTION)
		.with(ITEM_STATUS.NOT_APPLICABLE, (): TTone => TONE.NEUTRAL)
		.exhaustive();

export const outcomeTone = (outcome: TOutcome): TTone =>
	match(outcome)
		.with(OUTCOME.PASS, (): TTone => TONE.PASS)
		.with(OUTCOME.FAIL, (): TTone => TONE.FLAG)
		.exhaustive();

export const reviewTone = (state: TReviewState): TTone =>
	match(state)
		.with(REVIEW_STATE.AUTO, (): TTone => TONE.NEUTRAL)
		.with(REVIEW_STATE.PENDING, (): TTone => TONE.ATTENTION)
		.with(REVIEW_STATE.REVIEWED, (): TTone => TONE.PRIMARY)
		.exhaustive();

export const decisionTone = (decision: TKappaDecision): TTone =>
	match(decision)
		.with(KAPPA_DECISION.AUTOMATE, (): TTone => TONE.PASS)
		.with(KAPPA_DECISION.SUGGEST, (): TTone => TONE.ATTENTION)
		.with(KAPPA_DECISION.MANUAL, (): TTone => TONE.NEUTRAL)
		.with(KAPPA_DECISION.INSUFFICIENT, (): TTone => TONE.NEUTRAL)
		.exhaustive();

export const scoreTone = (score: number | null, passMark: number): TTone =>
	match(score)
		.with(null, (): TTone => TONE.NEUTRAL)
		.otherwise((value: number): TTone => (value >= passMark ? TONE.PASS : TONE.FLAG));
