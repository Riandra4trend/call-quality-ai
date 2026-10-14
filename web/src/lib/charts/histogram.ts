import { A } from "@mobily/ts-belt";
import type { THistogramBin } from "../api/insight-types";
import { columns, linear, niceMax, roundedTopBar, ticks } from "./scale";

export const HISTOGRAM = {
	WIDTH: 560,
	HEIGHT: 220,
	LEFT: 32,
	BOTTOM: 26,
	TOP: 14,
	BAR_MAX: 24,
	GAP: 2,
	RADIUS: 4,
	TICKS: 4,
	HIT_PAD: 6,
	SCORE_MAX: 100,
} as const;

const PLOT_W = HISTOGRAM.WIDTH - HISTOGRAM.LEFT;
const PLOT_H = HISTOGRAM.HEIGHT - HISTOGRAM.BOTTOM - HISTOGRAM.TOP;

export type THistogramColumn = {
	bin: THistogramBin;
	path: string | null;
	hit: { left: string; top: string; width: string; height: string };
	labelX: number;
	labelY: number;
	tipLeft: string;
	tipTop: string;
};

export type THistogramLayout = {
	columns: THistogramColumn[];
	ticks: { value: number; y: number }[];
	passX: number;
	plotTop: number;
	plotBottom: number;
};

const percent = (value: number, total: number): string => `${((value / total) * 100).toFixed(2)}%`;

export const histogramLayout = (
	bins: readonly THistogramBin[],
	passScore: number,
): THistogramLayout => {
	const counts = A.map(bins, (bin: THistogramBin) => bin.calls);
	const max = niceMax(
		A.reduce(counts, 0, (top: number, value: number) => Math.max(top, value)),
		HISTOGRAM.TICKS,
	);
	const bars = columns(
		counts,
		{ width: PLOT_W, height: PLOT_H },
		max,
		HISTOGRAM.BAR_MAX,
		HISTOGRAM.GAP,
	);
	const y = linear([0, max], [PLOT_H + HISTOGRAM.TOP, HISTOGRAM.TOP]);
	const placed = A.mapWithIndex(bars, (index: number, bar) => {
		const x = HISTOGRAM.LEFT + bar.x;
		const top = HISTOGRAM.TOP + bar.y;
		return {
			bin: bins[index],
			path: bar.height > 0 ? roundedTopBar({ ...bar, x, y: top }, HISTOGRAM.RADIUS) : null,
			hit: {
				left: percent(x - HISTOGRAM.HIT_PAD, HISTOGRAM.WIDTH),
				top: percent(HISTOGRAM.TOP, HISTOGRAM.HEIGHT),
				width: percent(bar.width + HISTOGRAM.HIT_PAD * 2, HISTOGRAM.WIDTH),
				height: percent(PLOT_H, HISTOGRAM.HEIGHT),
			},
			labelX: x + bar.width / 2,
			labelY: HISTOGRAM.TOP + PLOT_H + 18,
			tipLeft: percent(x + bar.width / 2, HISTOGRAM.WIDTH),
			tipTop: percent(top, HISTOGRAM.HEIGHT),
		};
	});
	return {
		columns: [...placed],
		ticks: [...A.map(ticks(max, HISTOGRAM.TICKS), (value: number) => ({ value, y: y(value) }))],
		passX: HISTOGRAM.LEFT + (passScore / HISTOGRAM.SCORE_MAX) * PLOT_W,
		plotTop: HISTOGRAM.TOP,
		plotBottom: HISTOGRAM.TOP + PLOT_H,
	};
};
