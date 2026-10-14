import { ITEM_STATUS, PII_KIND, SPEAKER } from "#/shared/domain";
import type { TItemResult, TLine } from "../api/types";
import { lineSegments, SEGMENT } from "./segments";
import { activeLineId, evidenceStart, flagMarks } from "./timeline";

const line = (id: string, start: number, end: number, text = "Selamat pagi"): TLine => ({
	id,
	speaker: SPEAKER.AGENT,
	start_s: start,
	end_s: end,
	text,
	confidence: 0.9,
	redactions: [],
});

describe("line segments", (): void => {
	it("turns placeholders into redaction chips and keeps the words around them", (): void => {
		const text = "NIK saya [NIK] ya Pak";
		const redacted = {
			...line("L001", 0, 4, text),
			redactions: [{ kind: PII_KIND.NIK, start: 9, end: 14, checksum: null }],
		};
		const segments = lineSegments(redacted, null);
		expect(segments.map((segment) => segment.kind)).toEqual([
			SEGMENT.TEXT,
			SEGMENT.REDACTION,
			SEGMENT.TEXT,
		]);
		expect(segments[0]).toMatchObject({ text: "NIK saya " });
		expect(segments[2]).toMatchObject({ text: " ya Pak" });
	});

	it("highlights the evidence span", (): void => {
		const segments = lineSegments(line("L001", 0, 4, "Halo, selamat pagi Bu"), [6, 18]);
		expect(segments.map((segment) => segment.kind)).toEqual([
			SEGMENT.TEXT,
			SEGMENT.HIGHLIGHT,
			SEGMENT.TEXT,
		]);
		expect(segments[1]).toMatchObject({ text: "selamat pagi" });
	});

	it("returns the whole text when there is nothing to mark", (): void => {
		expect(lineSegments(line("L001", 0, 1, "Iya."), null)).toEqual([
			{ kind: SEGMENT.TEXT, text: "Iya.", start: 0 },
		]);
	});
});

describe("timeline", (): void => {
	const lines = [line("L001", 1, 5), line("L002", 5.5, 9), line("L003", 8, 8.4)];

	it("finds the line being spoken, preferring the one that started last", (): void => {
		expect(activeLineId(lines, 3)).toBe("L001");
		expect(activeLineId(lines, 8.2)).toBe("L003");
		expect(activeLineId(lines, 20)).toBeNull();
	});

	it("starts evidence playback a little early, never before zero", (): void => {
		const evidence = {
			start_s: 10,
			end_s: 12,
			note: "match",
			line_id: "L001",
			speaker: null,
			quote: "",
			highlight: null,
		} as const;
		expect(evidenceStart(evidence)).toBe(8.5);
		expect(evidenceStart({ ...evidence, start_s: 0.5 })).toBe(0);
	});

	it("marks failed and pending items on the flag track", (): void => {
		const base = {
			title: "Greeting",
			evidence: [{ start_s: 3 }],
			critical: false,
		} as unknown as TItemResult;
		const items = [
			{ ...base, item_id: "a", status: ITEM_STATUS.FAIL },
			{ ...base, item_id: "b", status: ITEM_STATUS.PASS },
			{ ...base, item_id: "c", status: ITEM_STATUS.NEEDS_REVIEW },
		] as TItemResult[];
		expect(flagMarks(items).map((mark) => mark.itemId)).toEqual(["a", "c"]);
	});
});
