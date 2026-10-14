import { A } from "@mobily/ts-belt";

type TRgb = readonly [number, number, number];
type TMatrix = readonly [TRgb, TRgb, TRgb];

const HEX = /^#([0-9a-f]{2})([0-9a-f]{2})([0-9a-f]{2})$/i;
const DELTA_SCALE = 100;

export const CVD = {
	PROTAN: [
		[0.152286, 1.052583, -0.204868],
		[0.114503, 0.786281, 0.099216],
		[-0.003882, -0.048116, 1.051998],
	],
	DEUTAN: [
		[0.367322, 0.860646, -0.227968],
		[0.280085, 0.672501, 0.047413],
		[-0.01182, 0.04294, 0.968881],
	],
} as const satisfies Record<string, TMatrix>;

export const parseHex = (hex: string): TRgb => {
	const found = HEX.exec(hex);
	if (found === null) {
		throw new RangeError(hex);
	}
	return [
		Number.parseInt(found[1], 16) / 255,
		Number.parseInt(found[2], 16) / 255,
		Number.parseInt(found[3], 16) / 255,
	];
};

const linear = (channel: number): number =>
	channel <= 0.04045 ? channel / 12.92 : ((channel + 0.055) / 1.055) ** 2.4;

const toLinear = (rgb: TRgb): TRgb => [linear(rgb[0]), linear(rgb[1]), linear(rgb[2])];

const apply = (matrix: TMatrix, rgb: TRgb): TRgb => {
	const row = (index: 0 | 1 | 2): number =>
		Math.min(
			1,
			Math.max(
				0,
				matrix[index][0] * rgb[0] + matrix[index][1] * rgb[1] + matrix[index][2] * rgb[2],
			),
		);
	return [row(0), row(1), row(2)];
};

const oklab = (rgb: TRgb): TRgb => {
	const l = Math.cbrt(0.4122214708 * rgb[0] + 0.5363325363 * rgb[1] + 0.0514459929 * rgb[2]);
	const m = Math.cbrt(0.2119034982 * rgb[0] + 0.6806995451 * rgb[1] + 0.1073969566 * rgb[2]);
	const s = Math.cbrt(0.0883024619 * rgb[0] + 0.2817188376 * rgb[1] + 0.6299787005 * rgb[2]);
	return [
		0.2104542553 * l + 0.793617785 * m - 0.0040720468 * s,
		1.9779984951 * l - 2.428592205 * m + 0.4505937099 * s,
		0.0259040371 * l + 0.7827717662 * m - 0.808675766 * s,
	];
};

const distance = (first: TRgb, second: TRgb): number =>
	Math.sqrt(
		A.reduce(
			[0, 1, 2] as const,
			0,
			(sum: number, index: 0 | 1 | 2) => sum + (first[index] - second[index]) ** 2,
		),
	);

export const deltaE = (first: string, second: string, simulation?: TMatrix): number => {
	const prepare = (hex: string): TRgb => {
		const rgb = toLinear(parseHex(hex));
		return oklab(simulation ? apply(simulation, rgb) : rgb);
	};
	return distance(prepare(first), prepare(second)) * DELTA_SCALE;
};

const luminance = (hex: string): number => {
	const rgb = toLinear(parseHex(hex));
	return 0.2126 * rgb[0] + 0.7152 * rgb[1] + 0.0722 * rgb[2];
};

export const contrast = (foreground: string, background: string): number => {
	const first = luminance(foreground);
	const second = luminance(background);
	return (Math.max(first, second) + 0.05) / (Math.min(first, second) + 0.05);
};
