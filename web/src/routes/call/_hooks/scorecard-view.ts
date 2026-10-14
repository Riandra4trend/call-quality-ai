import { A, D } from "@mobily/ts-belt";
import { match } from "ts-pattern";
import type { TCallDetail, TItemResult, TLine } from "#/lib/api/types";
import { percent, seconds, signed } from "#/lib/format/number";
import { clock } from "#/lib/format/time";
import { CALL_MESSAGE } from "#/messages/call/message";
import { fill } from "#/messages/locale";
import { REASON_MESSAGE } from "#/messages/reason/message";
import { CATEGORY, ITEM_STATUS, type TCategory, type TItemStatus } from "#/shared/domain";
import { MEASURE, type TLayoutNote, type TMeasure } from "#/shared/reasons";

export type TItemGroup = { category: TCategory; items: TItemResult[] };

const ORDER: readonly TCategory[] = [CATEGORY.COMPLIANCE, CATEGORY.SERVICE, CATEGORY.CONVERSATION];
const STATUS_ORDER: readonly TItemStatus[] = [
	ITEM_STATUS.NEEDS_REVIEW,
	ITEM_STATUS.FAIL,
	ITEM_STATUS.PASS,
	ITEM_STATUS.NOT_APPLICABLE,
];

const rank = (item: TItemResult): number =>
	A.getIndexBy(STATUS_ORDER, (status: TItemStatus) => status === item.status) ?? 0;

export const groupItems = (items: readonly TItemResult[]): TItemGroup[] => [
	...A.filter(
		A.map(ORDER, (category: TCategory) => ({
			category,
			items: [
				...A.sortBy(
					A.filter(items, (item: TItemResult) => item.category === category),
					rank,
				),
			],
		})),
		(group: TItemGroup) => !A.isEmpty(group.items),
	),
];

export const linesById = (lines: readonly TLine[]): Record<string, TLine> =>
	D.fromPairs(A.map(lines, (line: TLine): [string, TLine] => [line.id, line]));

export const pendingCount = (items: readonly TItemResult[]): number =>
	A.filter(items, (item: TItemResult) => item.status === ITEM_STATUS.NEEDS_REVIEW).length;

const formatMeasure = (key: TMeasure, value: number): string =>
	match(key)
		.with(MEASURE.AT_S, (): string => clock(value))
		.with(MEASURE.LONGEST_S, (): string => seconds(value))
		.with(MEASURE.AGENT_SHARE, (): string => percent(value))
		.with(MEASURE.START, MEASURE.END, MEASURE.CHANGE, MEASURE.LOWEST, (): string => signed(value))
		.otherwise((): string => String(Math.round(value)));

export type TMeasureView = { key: string; label: string; value: string };

export const measures = (item: TItemResult): TMeasureView[] => [
	...A.map(D.toPairs(item.measured), ([key, value]) => ({
		key,
		label: (REASON_MESSAGE.MEASURE as Record<string, string>)[key] ?? key,
		value: formatMeasure(key as TMeasure, value),
	})),
];

export const reviewReasons = (call: TCallDetail): string[] => {
	const pending = pendingCount(call.items);
	return [
		...A.map(call.layout_notes, (note: TLayoutNote) => REASON_MESSAGE.LAYOUT_NOTE[note]),
		...(pending > 0 ? [fill(CALL_MESSAGE.PENDING_ITEMS, { count: pending })] : []),
	];
};
