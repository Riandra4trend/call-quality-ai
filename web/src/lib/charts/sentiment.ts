import { A } from "@mobily/ts-belt";
import type { TSentimentPoint } from "../api/types";
import { linear, polyline } from "./scale";

export const SENTIMENT = {
	WIDTH: 520,
	HEIGHT: 180,
	LEFT: 30,
	RIGHT: 10,
	TOP: 12,
	BOTTOM: 24,
	RADIUS: 4,
} as const;

export const SENTIMENT_HIT_PX = 28;

export type TSentimentDot = {
	point: TSentimentPoint;
	x: number;
	y: number;
	left: string;
	top: string;
};

export type TSentimentLayout = {
	path: string;
	dots: TSentimentDot[];
	zeroY: number;
	ticks: { value: number; y: number }[];
	timeTicks: { value: number; x: number }[];
};

const TICKS = [-1, -0.5, 0, 0.5, 1] as const;
const TIME_STEPS = 4;
const percent = (value: number, total: number): string => `${((value / total) * 100).toFixed(2)}%`;

export const sentimentLayout = (
	points: readonly TSentimentPoint[],
	duration: number,
): TSentimentLayout => {
	const x = linear([0, Math.max(duration, 1)], [SENTIMENT.LEFT, SENTIMENT.WIDTH - SENTIMENT.RIGHT]);
	const y = linear([-1, 1], [SENTIMENT.HEIGHT - SENTIMENT.BOTTOM, SENTIMENT.TOP]);
	const dots = A.map(points, (point: TSentimentPoint) => {
		const px = x(point.time_s);
		const py = y(point.score);
		return {
			point,
			x: px,
			y: py,
			left: percent(px, SENTIMENT.WIDTH),
			top: percent(py, SENTIMENT.HEIGHT),
		};
	});
	return {
		path: polyline(A.map(dots, (dot) => ({ x: dot.x, y: dot.y }))),
		dots: [...dots],
		zeroY: y(0),
		ticks: [...A.map(TICKS, (value: number) => ({ value, y: y(value) }))],
		timeTicks: [
			...A.makeWithIndex(TIME_STEPS + 1, (index: number) => {
				const value = (duration / TIME_STEPS) * index;
				return { value, x: x(value) };
			}),
		],
	};
};
