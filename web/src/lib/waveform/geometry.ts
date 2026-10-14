import { A } from "@mobily/ts-belt";

export type TLaneBox = { width: number; middle: number; halfHeight: number };

const MIN_HALF = 0.6;

const round = (value: number): string => value.toFixed(1);

export const lanePath = (peaks: readonly number[], box: TLaneBox): string => {
	if (A.isEmpty(peaks)) {
		return "";
	}
	const step = box.width / peaks.length;
	const offset = (peak: number): number => Math.max(MIN_HALF, peak * box.halfHeight);
	const top = A.mapWithIndex(
		peaks,
		(index: number, peak: number) =>
			`${round(index * step + step / 2)},${round(box.middle - offset(peak))}`,
	);
	const bottom = A.mapWithIndex(
		peaks,
		(index: number, peak: number) =>
			`${round(index * step + step / 2)},${round(box.middle + offset(peak))}`,
	);
	return `M${A.join(top, "L")}L${A.join(A.reverse(bottom), "L")}Z`;
};

export const normalise = (peaks: readonly number[]): number[] => {
	const loudest = A.reduce(peaks, 0, (max: number, peak: number) => Math.max(max, peak));
	return loudest > 0 ? [...A.map(peaks, (peak: number) => peak / loudest)] : [...peaks];
};

export const timeToX = (time: number, duration: number, width: number): number =>
	duration > 0 ? Math.min(width, Math.max(0, (time / duration) * width)) : 0;

export const xToTime = (x: number, width: number, duration: number): number =>
	width > 0 ? Math.min(duration, Math.max(0, (x / width) * duration)) : 0;
