import { useState } from "react";
import type { TEvidence, TItemResult } from "#/lib/api/types";

export const TAB = {
	TRANSCRIPT: "transcript",
	SCORECARD: "scorecard",
	CONVERSATION: "conversation",
	AUDIT: "audit",
} as const;
export type TTab = (typeof TAB)[keyof typeof TAB];

export type TFocus = { lineId: string | null; highlight: [number, number] | null; key: number };

export type TCallView = {
	focus: TFocus;
	focusEvidence: (evidence: TEvidence) => void;
	focusLine: (lineId: string) => void;
	tab: TTab;
	setTab: (tab: TTab) => void;
	editing: TItemResult | null;
	edit: (item: TItemResult) => void;
	closeEditor: () => void;
};

export const useCallView = (): TCallView => {
	const [focus, setFocus] = useState<TFocus>({ lineId: null, highlight: null, key: 0 });
	const [tab, setTab] = useState<TTab>(TAB.SCORECARD);
	const [editing, setEditing] = useState<TItemResult | null>(null);
	return {
		focus,
		focusEvidence: (evidence: TEvidence): void =>
			setFocus({ lineId: evidence.line_id, highlight: evidence.highlight, key: focus.key + 1 }),
		focusLine: (lineId: string): void => setFocus({ lineId, highlight: null, key: focus.key + 1 }),
		tab,
		setTab,
		editing,
		edit: setEditing,
		closeEditor: (): void => setEditing(null),
	};
};
