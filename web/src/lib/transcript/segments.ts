import { A, G } from "@mobily/ts-belt";
import { match, P } from "ts-pattern";
import type { TLine, TRedaction } from "../api/types";

export const SEGMENT = { TEXT: "text", REDACTION: "redaction", HIGHLIGHT: "highlight" } as const;

export type TSegment =
	| { kind: typeof SEGMENT.TEXT; text: string; start: number }
	| { kind: typeof SEGMENT.HIGHLIGHT; text: string; start: number }
	| { kind: typeof SEGMENT.REDACTION; redaction: TRedaction; start: number };

const inside = (range: [number, number] | null, position: number): boolean =>
	range !== null && position >= range[0] && position < range[1];

const cutPoints = (line: TLine, highlight: [number, number] | null): number[] => {
	const cuts = [
		0,
		line.text.length,
		...A.flat(A.map(line.redactions, (mark: TRedaction) => [mark.start, mark.end])),
		...(highlight ? [highlight[0], highlight[1]] : []),
	];
	const valid = A.filter(A.uniq(cuts), (at: number) => at >= 0 && at <= line.text.length);
	return [...A.sortBy(valid, (at: number) => at)];
};

const segmentAt = (
	line: TLine,
	from: number,
	to: number,
	highlight: [number, number] | null,
): TSegment | null => {
	const covering = A.find(
		line.redactions,
		(mark: TRedaction) => from >= mark.start && from < mark.end,
	);
	return match(covering)
		.with(P.nullish, (): TSegment => {
			const kind = inside(highlight, from) ? SEGMENT.HIGHLIGHT : SEGMENT.TEXT;
			return { kind, text: line.text.slice(from, to), start: from };
		})
		.otherwise((mark: TRedaction): TSegment | null =>
			mark.start === from ? { kind: SEGMENT.REDACTION, redaction: mark, start: from } : null,
		);
};

export const lineSegments = (line: TLine, highlight: [number, number] | null): TSegment[] => {
	const points = cutPoints(line, highlight);
	const pieces = A.mapWithIndex(A.take(points, points.length - 1), (index: number, from: number) =>
		segmentAt(line, from, points[index + 1], highlight),
	);
	return [
		...A.filter(pieces, (piece: TSegment | null): piece is TSegment => G.isNotNullable(piece)),
	];
};
