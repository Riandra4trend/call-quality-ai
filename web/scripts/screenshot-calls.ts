import type { APIRequestContext } from "@playwright/test";

type TCallRow = { id: string; layout: string; redaction_count: number; failed_items: string[] };
type TCallPage = { items: TCallRow[] };
type TItem = { item_id: string; title: string; status: string; reason: string };
export type TLine = { id: string; speaker: string; start_s: number; text: string };
type TCallDetail = { id: string; items: TItem[]; lines: TLine[] };
export type TParaphrase = { callId: string; title: string; line: TLine };

const FAILED_CALLS = "/api/calls?outcome=fail&page_size=100&sort=started_at";
const STEREO = "stereo";
const AGENT = "agent";
const FAIL = "fail";
const MISSING = "missing";
const DISCLOSURE = "recording-disclosure";
const RECORDED = /\brekam\b/i;
const FLAGGED = ["no-otp-request", "no-misleading-promise", "fair-collection", "greeting"] as const;
const ERROR = {
	NO_CALL: "no failed call to show",
	NO_PARAPHRASE: "no failed call where the agent disclosed the recording in other words",
} as const;

const failedCalls = async (request: APIRequestContext, base: string): Promise<TCallRow[]> => {
	const response = await request.get(`${base}${FAILED_CALLS}`);
	return ((await response.json()) as TCallPage).items;
};

const flagRank = (call: TCallRow): number =>
	FLAGGED.reduce(
		(best: number, item: string, index: number) =>
			call.failed_items.includes(item) ? Math.max(best, FLAGGED.length - index) : best,
		0,
	);

const showcaseRank = (call: TCallRow): number =>
	(call.layout === STEREO ? 20 : 0) + flagRank(call) * 4 + Math.min(call.redaction_count, 3) * 2;

/** The failed stereo call with the most telling flag and some redacted numbers. */
export const pickFlaggedCall = async (
	request: APIRequestContext,
	base: string,
): Promise<string> => {
	const ranked = [...(await failedCalls(request, base))].sort(
		(a: TCallRow, b: TCallRow) => showcaseRank(b) - showcaseRank(a),
	);
	const best = ranked[0];
	if (best === undefined) {
		throw new Error(ERROR.NO_CALL);
	}
	return best.id;
};

const paraphraseIn = (detail: TCallDetail): TParaphrase | undefined => {
	const item = detail.items.find(
		(entry: TItem) =>
			entry.item_id === DISCLOSURE && entry.status === FAIL && entry.reason === MISSING,
	);
	const line = detail.lines.find(
		(entry: TLine) => entry.speaker === AGENT && RECORDED.test(entry.text),
	);
	return item === undefined || line === undefined
		? undefined
		: { callId: detail.id, title: item.title, line };
};

/**
 * A call the engine failed for a missing recording notice although the agent gave it in other
 * words: the case an override exists for. Fewest failed items first, so the override matters.
 */
export const pickParaphrase = async (
	request: APIRequestContext,
	base: string,
): Promise<TParaphrase> => {
	const candidates = (await failedCalls(request, base))
		.filter((call: TCallRow) => call.layout === STEREO && call.failed_items.includes(DISCLOSURE))
		.sort((a: TCallRow, b: TCallRow) => a.failed_items.length - b.failed_items.length);
	for (const call of candidates) {
		const response = await request.get(`${base}/api/calls/${call.id}`);
		const found = paraphraseIn((await response.json()) as TCallDetail);
		if (found !== undefined) {
			return found;
		}
	}
	throw new Error(ERROR.NO_PARAPHRASE);
};

const clock = (seconds: number): string =>
	`${Math.floor(seconds / 60)}:${String(Math.floor(seconds % 60)).padStart(2, "0")}`;

/** The reviewer's reason, quoting the line the engine missed. */
export const overrideReason = (line: TLine): string =>
	`At ${clock(line.start_s)} the agent says "${line.text}" That is the recording notice in other words, so it passes.`;
