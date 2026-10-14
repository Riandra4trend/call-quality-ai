import type { TCallDetail } from "#/lib/api/types";
import { score } from "#/lib/format/number";
import { clock, dateTime } from "#/lib/format/time";
import { CALL_MESSAGE } from "#/messages/call/message";
import { COMMON_MESSAGE } from "#/messages/common/message";
import { fill } from "#/messages/locale";
import { STATUS_MESSAGE } from "#/messages/status/message";

export type TMeta = { label: string; value: string; title: string };

const meta = (label: string, value: string, title?: string): TMeta => ({
	label,
	value,
	title: title ?? value,
});

export const headerMeta = (call: TCallDetail): TMeta[] => [
	meta(
		CALL_MESSAGE.AGENT,
		fill(CALL_MESSAGE.AGENT_VALUE, { name: call.agent.name, team: call.agent.team }),
	),
	meta(CALL_MESSAGE.STARTED, dateTime(call.started_at)),
	meta(CALL_MESSAGE.DURATION, clock(call.duration_s)),
	meta(
		CALL_MESSAGE.RECORDING,
		STATUS_MESSAGE.LAYOUT[call.layout],
		STATUS_MESSAGE.LAYOUT_LONG[call.layout],
	),
	meta(
		CALL_MESSAGE.RUBRIC,
		fill(CALL_MESSAGE.RUBRIC_VALUE, { id: call.rubric_id, version: call.rubric_version }),
	),
	meta(
		CALL_MESSAGE.ENGINES,
		fill(CALL_MESSAGE.ENGINES_VALUE, {
			asr: call.asr_engine,
			judge: call.judge_engine ?? CALL_MESSAGE.JUDGE_OFF,
		}),
	),
];

export const scoreHint = (call: TCallDetail): string => {
	const passMark = fill(CALL_MESSAGE.PASS_MARK, { score: call.pass_score });
	return call.auto_score === call.score
		? passMark
		: fill(COMMON_MESSAGE.PAIR, {
				first: passMark,
				second: fill(CALL_MESSAGE.ENGINE_SCORE, { score: score(call.auto_score) }),
			});
};
