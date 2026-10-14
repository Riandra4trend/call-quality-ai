import type { TCategory, TItemType } from "#/shared/domain";
import type { TCallSummary } from "./types";

export type TTotals = {
	calls: number;
	average_score: number | null;
	pass_rate: number | null;
	critical_calls: number;
	pending_review: number;
	reviewed: number;
	redactions: number;
	audio_hours: number;
	first_call: string | null;
	last_call: string | null;
	pass_score: number | null;
};

export type THistogramBin = { from: number; to: number; calls: number };

export type TItemRate = {
	item_id: string;
	title: string;
	category: TCategory;
	critical: boolean;
	decided: number;
	failed: number;
	pending: number;
	fail_rate: number | null;
};

export type TAgentRow = {
	agent_id: string;
	name: string;
	team: string;
	calls: number;
	average_score: number | null;
	pass_rate: number;
	critical_calls: number;
};

export type TSpread = { median: number | null; lowest: number | null; below_pass: number };

export type TDay = { day: string; calls: number; average_score: number | null; pass_rate: number };

export type TOverview = {
	totals: TTotals;
	histogram: THistogramBin[];
	spread: TSpread;
	items: TItemRate[];
	agents: TAgentRow[];
	daily: TDay[];
	redactions: Record<string, number>;
	layouts: Record<string, number>;
	attention: TCallSummary[];
};

export type TRubricItem = {
	id: string;
	title: string;
	description: string;
	category: TCategory;
	weight: number;
	critical: boolean;
	applies_to: string[];
	type: TItemType;
	speaker?: string;
	phrases?: string[];
	within_seconds?: number | null;
	in_last_seconds?: number | null;
	before?: string | null;
	after?: string | null;
	negation_window?: number;
	max_seconds?: number;
	max_hold_seconds?: number;
	min_share?: number;
	max_share?: number;
	max_count?: number;
	min_overlap_seconds?: number;
	min_end?: number;
	max_drop?: number;
	question?: string;
	evidence_speaker?: string;
};

export type TRubric = {
	id: string;
	version: number;
	name: string;
	language: string;
	pass_score: number;
	synonyms: Record<string, string[]>;
	items: TRubricItem[];
};
