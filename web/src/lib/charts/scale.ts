import { A } from "@mobily/ts-belt";

export type TScale = (value: number) => number;

export const linear =
	(domain: readonly [number, number], range: readonly [number, number]): TScale =>
	(value: number): number => {
		const span = domain[1] - domain[0];
		const share = span === 0 ? 0 : (value - domain[0]) / span;
		return range[0] + share * (range[1] - range[0]);
	};

const NICE_STEPS = [1, 1.5, 2, 2.5, 3, 4, 5, 6, 8, 10] as const;

export const niceMax = (value: number, tickCount = 4): number => {
	if (value <= 0) {
		return tickCount;
	}
	const raw = value / tickCount;
	const magnitude = 10 ** Math.floor(Math.log10(raw));
	const step = A.find(NICE_STEPS, (candidate: number) => candidate * magnitude >= raw) ?? 10;
	return step * magnitude * tickCount;
};

export const ticks = (max: number, count: number): number[] => [
	...A.makeWithIndex(count + 1, (index: number) => (max / count) * index),
];

export type TBar = { x: number; y: number; width: number; height: number };

export const columns = (
	values: readonly number[],
	box: { width: number; height: number },
	maxValue: number,
	maxThickness: number,
	gap: number,
): TBar[] => {
	const slot = values.length > 0 ? box.width / values.length : 0;
	const thickness = Math.max(1, Math.min(maxThickness, slot - gap));
	const scale = linear([0, maxValue], [0, box.height]);
	return [
		...A.mapWithIndex(values, (index: number, value: number) => {
			const height = scale(value);
			return {
				x: index * slot + (slot - thickness) / 2,
				y: box.height - height,
				width: thickness,
				height,
			};
		}),
	];
};

export type TPoint = { x: number; y: number };

export const polyline = (points: readonly TPoint[]): string =>
	A.isEmpty(points)
		? ""
		: `M${A.join(
				A.map(points, (point: TPoint) => `${point.x.toFixed(1)},${point.y.toFixed(1)}`),
				"L",
			)}`;

export const roundedTopBar = (bar: TBar, radius: number): string => {
	const r = Math.min(radius, bar.width / 2, bar.height);
	const bottom = bar.y + bar.height;
	const right = bar.x + bar.width;
	return `M${bar.x},${bottom}V${bar.y + r}Q${bar.x},${bar.y} ${bar.x + r},${bar.y}H${right - r}Q${right},${bar.y} ${right},${bar.y + r}V${bottom}Z`;
};

export const roundedEndBar = (bar: TBar, radius: number): string => {
	const r = Math.min(radius, bar.height / 2, bar.width);
	const right = bar.x + bar.width;
	const bottom = bar.y + bar.height;
	return `M${bar.x},${bar.y}H${right - r}Q${right},${bar.y} ${right},${bar.y + r}V${bottom - r}Q${right},${bottom} ${right - r},${bottom}H${bar.x}Z`;
};
