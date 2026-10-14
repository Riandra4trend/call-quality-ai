import { columns, linear, niceMax, polyline, roundedTopBar, ticks } from "./charts/scale";
import { clock, preciseClock } from "./format/time";
import { lanePath, normalise, timeToX, xToTime } from "./waveform/geometry";

describe("waveform geometry", (): void => {
	it("draws a mirrored lane around its middle", (): void => {
		const path = lanePath([0, 1], { width: 100, middle: 20, halfHeight: 10 });
		expect(path.startsWith("M25.0,19.4L75.0,10.0L75.0,30.0L25.0,20.6Z")).toBe(true);
		expect(lanePath([], { width: 100, middle: 20, halfHeight: 10 })).toBe("");
	});

	it("normalises to the loudest peak and maps time to pixels both ways", (): void => {
		expect(normalise([0.1, 0.4, 0.2])).toEqual([0.25, 1, 0.5]);
		expect(timeToX(30, 120, 800)).toBe(200);
		expect(xToTime(200, 800, 120)).toBe(30);
		expect(timeToX(500, 120, 800)).toBe(800);
	});
});

describe("chart geometry", (): void => {
	it("rounds axis maxima to clean numbers", (): void => {
		expect(niceMax(37)).toBe(40);
		expect(niceMax(0)).toBe(4);
		expect(niceMax(106)).toBe(120);
		expect(niceMax(180)).toBe(200);
		expect(ticks(40, 4)).toEqual([0, 10, 20, 30, 40]);
	});

	it("caps column thickness and keeps a gap between columns", (): void => {
		const bars = columns([10, 20], { width: 200, height: 100 }, 20, 24, 2);
		expect(bars[0]).toEqual({ x: 38, y: 50, width: 24, height: 50 });
		expect(bars[1].height).toBe(100);
	});

	it("builds paths", (): void => {
		expect(linear([0, 10], [0, 100])(5)).toBe(50);
		expect(
			polyline([
				{ x: 0, y: 1 },
				{ x: 2, y: 3 },
			]),
		).toBe("M0.0,1.0L2.0,3.0");
		expect(roundedTopBar({ x: 0, y: 0, width: 10, height: 20 }, 4)).toContain("Q0,0 4,0");
	});
});

describe("time format", (): void => {
	it("prints clocks for timestamps", (): void => {
		expect(clock(0)).toBe("0:00");
		expect(clock(75.9)).toBe("1:15");
		expect(clock(3725)).toBe("1:02:05");
		expect(preciseClock(12.34)).toBe("0:12.3");
	});
});
