import type {
	TCallType,
	TCategory,
	TDecision,
	TDirection,
	TEvidenceNote,
	TItemStatus,
	TItemType,
	TKappaDecision,
	TLayout,
	TOutcome,
	TPiiKind,
	TReviewState,
	TSpeaker,
} from "#/shared/domain";
import type { TKappaBand, TLayoutNote, TProblem, TReason } from "#/shared/reasons";

export type TAgent = { id: string; name: string; team: string };

export type TCallSummary = {
	id: string;
	reference: string;
	call_type: TCallType;
	direction: TDirection;
	agent: TAgent;
	started_at: string;
	duration_s: number;
	score: number | null;
	auto_score: number | null;
	outcome: TOutcome;
	auto_outcome: TOutcome;
	critical_failed: boolean;
	needs_review: boolean;
	review_state: TReviewState;
	layout: TLayout;
	failed_items: string[];
	redaction_count: number;
};

export type TCallPage = { items: TCallSummary[]; total: number; page: number; page_size: number };

export type TRedaction = { kind: TPiiKind; start: number; end: number; checksum: boolean | null };

export type TLine = {
	id: string;
	speaker: TSpeaker;
	start_s: number;
	end_s: number;
	text: string;
	confidence: number;
	redactions: TRedaction[];
};

export type TEvidence = {
	start_s: number;
	end_s: number;
	note: TEvidenceNote;
	line_id: string | null;
	speaker: TSpeaker | null;
	quote: string;
	highlight: [number, number] | null;
};

export type TOverride = {
	from_status: TItemStatus;
	to_status: TItemStatus;
	reason: string;
	reviewer: string;
	created_at: string;
};

export type TItemResult = {
	item_id: string;
	title: string;
	category: TCategory;
	item_type: TItemType;
	weight: number;
	critical: boolean;
	status: TItemStatus;
	auto_status: TItemStatus;
	reason: TReason;
	confidence: number;
	evidence: TEvidence[];
	measured: Record<string, number>;
	problems: TProblem[];
	override: TOverride | null;
};

export type TMetrics = {
	duration: number;
	agent_talk_s: number | null;
	customer_talk_s: number | null;
	agent_share: number | null;
	silence_s: number;
	longest_silence_s: number;
	overlap_s: number | null;
	interruptions_by_agent: number | null;
	interruptions_by_customer: number | null;
};

export type TSentimentPoint = { line_id: string; time_s: number; score: number; smoothed: number };
export type TSentiment = { start: number; end: number; change: number; points: TSentimentPoint[] };
export type TSpan = { kind: TPiiKind; line_id: string; start_s: number; end_s: number };

export type TCallDetail = TCallSummary & {
	layout_confidence: number;
	layout_notes: TLayoutNote[];
	asr_engine: string;
	judge_engine: string | null;
	rubric_id: string;
	rubric_version: number;
	pass_score: number;
	lines: TLine[];
	items: TItemResult[];
	metrics: TMetrics;
	sentiment: TSentiment | null;
	redacted_spans: TSpan[];
};

export type TWaveform = { duration_s: number; lanes: { speaker: TSpeaker; peaks: number[] }[] };

export type TAuditEntry = {
	id: number;
	action: string;
	actor: string;
	detail: Record<string, unknown>;
	created_at: string;
};

export type TOverrideInput = { status: TDecision; reason: string };
export type TCallQuery = Record<string, string | number | undefined>;

export type TKappa = {
	kappa: number | null;
	observed: number;
	expected: number;
	n: number;
	labels: string[];
	matrix: number[][];
	band: TKappaBand;
};

export type TItemAgreement = TKappa & {
	item_id: string;
	title: string;
	decision: TKappaDecision;
	engine_fail: number;
	human_fail: number;
	deferred: number;
};

export type TCalibration = {
	calls: number;
	created_at: string;
	rubric_id: string;
	rubric_version: number;
	outcome: TKappa;
	score_bands: TKappa;
	items: TItemAgreement[];
};
