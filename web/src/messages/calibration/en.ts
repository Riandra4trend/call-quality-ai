export const CALIBRATION_EN = {
	TITLE: "Calibration",
	SUBTITLE: "Automatic scores against human QA labels on the same {calls} calls, rubric {rubric}",
	OUTCOME_TITLE: "Pass or fail agreement",
	OUTCOME_HINT: "Cohen's kappa on the call outcome, {agreement} raw agreement",
	BANDS_TITLE: "Score band agreement",
	BANDS_HINT: "Quadratic weighted kappa on bands A to D, {agreement} raw agreement",
	AUTOMATED_TITLE: "Items scored automatically",
	AUTOMATED_HINT: "Kappa of 0.8 or more on this sample",
	ITEMS_TITLE: "Agreement per rubric item",
	ITEMS_CAPTION:
		"An item earns automatic scoring at kappa 0.8, is suggested to a reviewer from 0.6, and stays with reviewers below that.",
	ITEM: "Rubric item",
	COMPARED: "Calls compared",
	KAPPA: "Kappa",
	AGREEMENT: "Agreement",
	ENGINE_FAILS: "Engine fails",
	HUMAN_FAILS: "Human fails",
	DEFERRED: "Sent to review",
	DECISION: "Decision",
	KAPPA_BAR: "Kappa {value}",
	EXPLAIN_TITLE: "How to read this",
	EXPLAIN_KAPPA:
		"Kappa corrects raw agreement for the agreement two raters would reach by chance: 1 is perfect, 0 is no better than chance.",
	EXPLAIN_UNDEFINED:
		"Undefined means both sides gave a single answer on every call, so chance explains everything; read the raw agreement and counts instead.",
	EXPLAIN_DEFERRED:
		"Calls the engine sends to a reviewer are counted apart: a deferral is neither an agreement nor a disagreement.",
	HONESTY:
		"These human labels are synthetic: they record what each generated call was scripted to contain, including cases written to be hard for the engine. Calibrate on your own analysts' scores before trusting any item.",
	RUN_AT: "Run {time}",
	KAPPA_VALUE: "{kappa} · {band}",
	RUBRIC_VALUE: "{id} v{version}",
} as const;
