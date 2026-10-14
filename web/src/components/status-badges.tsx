import {
	BadgeCheck,
	CircleCheck,
	CircleDashed,
	CircleMinus,
	CircleX,
	Eye,
	Hourglass,
	type LucideIcon,
	ShieldAlert,
	TriangleAlert,
	UserCheck,
} from "lucide-react";
import type { FC, ReactElement } from "react";
import { match } from "ts-pattern";
import { decisionTone, itemTone, outcomeTone, reviewTone, TONE } from "#/lib/status";
import { REASON_MESSAGE } from "#/messages/reason/message";
import { STATUS_MESSAGE } from "#/messages/status/message";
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
import { ToneBadge } from "./tone-badge";

type TItemStatusBadgeProps = { status: TItemStatus };
type TOutcomeBadgeProps = { outcome: TOutcome };
type TReviewBadgeProps = { state: TReviewState };
type TDecisionBadgeProps = { decision: TKappaDecision };

const itemIcon = (status: TItemStatus): LucideIcon =>
	match(status)
		.with(ITEM_STATUS.PASS, (): LucideIcon => CircleCheck)
		.with(ITEM_STATUS.FAIL, (): LucideIcon => CircleX)
		.with(ITEM_STATUS.NEEDS_REVIEW, (): LucideIcon => TriangleAlert)
		.with(ITEM_STATUS.NOT_APPLICABLE, (): LucideIcon => CircleMinus)
		.exhaustive();

const outcomeIcon = (outcome: TOutcome): LucideIcon =>
	match(outcome)
		.with(OUTCOME.PASS, (): LucideIcon => CircleCheck)
		.with(OUTCOME.FAIL, (): LucideIcon => CircleX)
		.exhaustive();

const reviewIcon = (state: TReviewState): LucideIcon =>
	match(state)
		.with(REVIEW_STATE.AUTO, (): LucideIcon => BadgeCheck)
		.with(REVIEW_STATE.PENDING, (): LucideIcon => Hourglass)
		.with(REVIEW_STATE.REVIEWED, (): LucideIcon => UserCheck)
		.exhaustive();

const decisionIcon = (decision: TKappaDecision): LucideIcon =>
	match(decision)
		.with(KAPPA_DECISION.AUTOMATE, (): LucideIcon => CircleCheck)
		.with(KAPPA_DECISION.SUGGEST, (): LucideIcon => Eye)
		.with(KAPPA_DECISION.MANUAL, (): LucideIcon => UserCheck)
		.with(KAPPA_DECISION.INSUFFICIENT, (): LucideIcon => CircleDashed)
		.exhaustive();

export const ItemStatusBadge: FC<TItemStatusBadgeProps> = (props): ReactElement => (
	<ToneBadge
		tone={itemTone(props.status)}
		icon={itemIcon(props.status)}
		label={STATUS_MESSAGE.ITEM[props.status]}
	/>
);

export const OutcomeBadge: FC<TOutcomeBadgeProps> = (props): ReactElement => (
	<ToneBadge
		tone={outcomeTone(props.outcome)}
		icon={outcomeIcon(props.outcome)}
		label={STATUS_MESSAGE.OUTCOME[props.outcome]}
	/>
);

export const CriticalBadge: FC = (): ReactElement => (
	<ToneBadge tone={TONE.FLAG} icon={ShieldAlert} label={STATUS_MESSAGE.CRITICAL} />
);

export const ReviewBadge: FC<TReviewBadgeProps> = (props): ReactElement => (
	<ToneBadge
		tone={reviewTone(props.state)}
		icon={reviewIcon(props.state)}
		label={STATUS_MESSAGE.REVIEW[props.state]}
	/>
);

export const DecisionBadge: FC<TDecisionBadgeProps> = (props): ReactElement => (
	<ToneBadge
		tone={decisionTone(props.decision)}
		icon={decisionIcon(props.decision)}
		label={REASON_MESSAGE.KAPPA_DECISION[props.decision]}
	/>
);
