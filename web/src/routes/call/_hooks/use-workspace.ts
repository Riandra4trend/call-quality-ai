import type { UseMutationResult, UseQueryResult } from "@tanstack/react-query";
import type { TAuditEntry, TCallDetail, TEvidence, TLine } from "#/lib/api/types";
import { activeLineId, evidenceStart } from "#/lib/transcript/timeline";
import { REVIEW_STATE } from "#/shared/domain";
import { linesById } from "./scorecard-view";
import { useAudit, usePlaybackAudit, useReview, useWaveform } from "./use-call";
import { type TCallView, useCallView } from "./use-call-view";
import { type TPlayer, usePlayer } from "./use-player";
import { type TWaveformView, waveformView } from "./use-waveform-view";

export type TWorkspace = {
	view: TCallView;
	player: TPlayer;
	wave: TWaveformView;
	lines: Record<string, TLine>;
	activeId: string | null;
	locked: boolean;
	audit: UseQueryResult<TAuditEntry[]>;
	review: UseMutationResult<TCallDetail, Error, boolean>;
	playEvidence: (evidence: TEvidence) => void;
	playLine: (line: TLine) => void;
};

export const useWorkspace = (call: TCallDetail): TWorkspace => {
	const view = useCallView();
	const waveform = useWaveform(call.id);
	const audit = useAudit(call.id);
	const review = useReview(call.id);
	const player = usePlayer(call.duration_s, usePlaybackAudit(call.id));
	return {
		view,
		player,
		wave: waveformView(
			waveform.data,
			call.redacted_spans,
			call.items,
			player.duration,
			player.time,
		),
		lines: linesById(call.lines),
		activeId: activeLineId(call.lines, player.time),
		locked: call.review_state === REVIEW_STATE.REVIEWED,
		audit,
		review,
		playEvidence: (evidence: TEvidence): void => {
			view.focusEvidence(evidence);
			player.seek(evidenceStart(evidence), true);
		},
		playLine: (line: TLine): void => {
			view.focusLine(line.id);
			player.seek(line.start_s, true);
		},
	};
};
