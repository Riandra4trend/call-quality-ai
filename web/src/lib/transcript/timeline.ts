import { A } from "@mobily/ts-belt";
import { ITEM_STATUS } from "#/shared/domain";
import type { TEvidence, TItemResult, TLine, TSpan } from "../api/types";

const GRACE_S = 0.35;
const LEAD_IN_S = 1.5;

export const activeLineId = (lines: readonly TLine[], time: number): string | null => {
	const current = A.filter(
		lines,
		(line: TLine) => line.start_s - GRACE_S <= time && time <= line.end_s + GRACE_S,
	);
	const latest = A.reduce(current, null as TLine | null, (best: TLine | null, line: TLine) =>
		best === null || line.start_s >= best.start_s ? line : best,
	);
	return latest?.id ?? null;
};

export const leadIn = (at: number): number => Math.max(0, at - LEAD_IN_S);

export const evidenceStart = (evidence: TEvidence): number => leadIn(evidence.start_s);

export type TFlagMark = { itemId: string; title: string; at: number; critical: boolean };

export const flagMarks = (items: readonly TItemResult[]): TFlagMark[] => {
	const flagged = A.filter(
		items,
		(item: TItemResult) =>
			item.status === ITEM_STATUS.FAIL || item.status === ITEM_STATUS.NEEDS_REVIEW,
	);
	const marks = A.map(flagged, (item: TItemResult) =>
		A.map(A.take(item.evidence, 3), (evidence: TEvidence) => ({
			itemId: item.item_id,
			title: item.title,
			at: evidence.start_s,
			critical: item.critical,
		})),
	);
	return [...A.flat(marks)];
};

export const spansOfLine = (spans: readonly TSpan[], lineId: string): TSpan[] => [
	...A.filter(spans, (span: TSpan) => span.line_id === lineId),
];
