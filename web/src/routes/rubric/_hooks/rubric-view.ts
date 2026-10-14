import { A, G } from "@mobily/ts-belt";
import type { TRubric, TRubricItem } from "#/lib/api/insight-types";
import { percent } from "#/lib/format/number";
import { fill } from "#/messages/locale";
import { RUBRIC_MESSAGE } from "#/messages/rubric/message";
import { STATUS_MESSAGE } from "#/messages/status/message";
import {
	CATEGORY,
	ITEM_TYPE,
	type TCallType,
	type TCategory,
	type TSpeaker,
} from "#/shared/domain";

export type TRubricGroup = { category: TCategory; items: TRubricItem[] };

const ORDER: readonly TCategory[] = [CATEGORY.COMPLIANCE, CATEGORY.SERVICE, CATEGORY.CONVERSATION];

export const groupRubric = (rubric: TRubric): TRubricGroup[] => [
	...A.map(ORDER, (category: TCategory) => ({
		category,
		items: [...A.filter(rubric.items, (item: TRubricItem) => item.category === category)],
	})),
];

const titleOf = (rubric: TRubric, id: string): string =>
	A.find(rubric.items, (item: TRubricItem) => item.id === id)?.title ?? id;

const phraseRules = (item: TRubricItem, rubric: TRubric): string[] => [
	...(item.speaker
		? [
				fill(RUBRIC_MESSAGE.SAID_BY, {
					speaker: STATUS_MESSAGE.SPEAKER[item.speaker as TSpeaker] ?? item.speaker,
				}),
			]
		: []),
	...(G.isNumber(item.within_seconds)
		? [fill(RUBRIC_MESSAGE.WITHIN, { seconds: item.within_seconds })]
		: []),
	...(G.isNumber(item.in_last_seconds)
		? [fill(RUBRIC_MESSAGE.IN_LAST, { seconds: item.in_last_seconds })]
		: []),
	...(item.before ? [fill(RUBRIC_MESSAGE.BEFORE, { item: titleOf(rubric, item.before) })] : []),
	...(item.after ? [fill(RUBRIC_MESSAGE.AFTER, { item: titleOf(rubric, item.after) })] : []),
	...(item.type === ITEM_TYPE.FORBIDDEN_PHRASE && (item.negation_window ?? 0) > 0
		? [RUBRIC_MESSAGE.NEGATION]
		: []),
];

export const ruleLines = (item: TRubricItem, rubric: TRubric): string[] => {
	const byType: Record<string, () => string[]> = {
		[ITEM_TYPE.REQUIRED_PHRASE]: (): string[] => phraseRules(item, rubric),
		[ITEM_TYPE.FORBIDDEN_PHRASE]: (): string[] => phraseRules(item, rubric),
		[ITEM_TYPE.DEAD_AIR]: (): string[] => [
			fill(RUBRIC_MESSAGE.DEAD_AIR, {
				seconds: item.max_seconds ?? 0,
				hold: item.max_hold_seconds ?? 0,
			}),
		],
		[ITEM_TYPE.TALK_RATIO]: (): string[] => [
			fill(RUBRIC_MESSAGE.TALK, {
				min: percent(item.min_share ?? 0),
				max: percent(item.max_share ?? 1),
			}),
		],
		[ITEM_TYPE.INTERRUPTIONS]: (): string[] => [
			fill(RUBRIC_MESSAGE.INTERRUPTIONS, {
				count: item.max_count ?? 0,
				seconds: item.min_overlap_seconds ?? 0,
			}),
		],
		[ITEM_TYPE.SENTIMENT]: (): string[] => [
			fill(RUBRIC_MESSAGE.SENTIMENT, { min: item.min_end ?? 0, drop: item.max_drop ?? 0 }),
		],
		[ITEM_TYPE.LLM_JUDGEMENT]: (): string[] => [
			fill(RUBRIC_MESSAGE.QUESTION, { question: item.question ?? "" }),
		],
	};
	return byType[item.type]?.() ?? [];
};

export const appliesTo = (item: TRubricItem): string =>
	A.isEmpty(item.applies_to)
		? RUBRIC_MESSAGE.ALL_TYPES
		: A.join(
				A.map(
					item.applies_to,
					(type: string) => STATUS_MESSAGE.CALL_TYPE[type as TCallType] ?? type,
				),
				", ",
			);
