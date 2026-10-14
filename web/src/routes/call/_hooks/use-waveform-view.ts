import { A } from "@mobily/ts-belt";
import type { MouseEvent } from "react";
import type { TItemResult, TSpan, TWaveform } from "#/lib/api/types";
import { flagMarks, type TFlagMark } from "#/lib/transcript/timeline";
import { lanePath, normalise, timeToX, xToTime } from "#/lib/waveform/geometry";
import type { TSpeaker } from "#/shared/domain";

export const WAVE = { WIDTH: 1000, LANE: 52, PAD: 4 } as const;

export type TLaneView = { speaker: TSpeaker; path: string; top: number };
export type TBand = { key: string; x: number; width: number; left: string; size: string };
export type TPlacedFlag = TFlagMark & { left: string };

export type TWaveformView = {
	lanes: TLaneView[];
	height: number;
	bands: TBand[];
	flags: TPlacedFlag[];
	playheadX: number;
	seekFromClick: (event: MouseEvent<HTMLElement>) => number;
};

const percent = (value: number, total: number): string => `${((value / total) * 100).toFixed(3)}%`;

export const waveformView = (
	waveform: TWaveform | undefined,
	spans: readonly TSpan[],
	items: readonly TItemResult[],
	duration: number,
	time: number,
): TWaveformView => {
	const lanes = A.mapWithIndex(waveform?.lanes ?? [], (index: number, lane) => ({
		speaker: lane.speaker,
		top: index * WAVE.LANE,
		path: lanePath(normalise(lane.peaks), {
			width: WAVE.WIDTH,
			middle: index * WAVE.LANE + WAVE.LANE / 2,
			halfHeight: WAVE.LANE / 2 - WAVE.PAD,
		}),
	}));
	const bands = A.mapWithIndex(spans, (index: number, span: TSpan) => {
		const x = timeToX(span.start_s, duration, WAVE.WIDTH);
		const width = Math.max(2, timeToX(span.end_s, duration, WAVE.WIDTH) - x);
		return {
			key: `${span.line_id}-${index}`,
			x,
			width,
			left: percent(x, WAVE.WIDTH),
			size: percent(width, WAVE.WIDTH),
		};
	});
	const flags = A.map(flagMarks(items), (mark: TFlagMark) => ({
		...mark,
		left: percent(timeToX(mark.at, duration, WAVE.WIDTH), WAVE.WIDTH),
	}));
	return {
		lanes: [...lanes],
		height: Math.max(1, lanes.length) * WAVE.LANE,
		bands: [...bands],
		flags: [...flags],
		playheadX: timeToX(time, duration, WAVE.WIDTH),
		seekFromClick: (event: MouseEvent<HTMLElement>): number => {
			const box = event.currentTarget.getBoundingClientRect();
			return xToTime(event.clientX - box.left, box.width, duration);
		},
	};
};
