import { A } from "@mobily/ts-belt";
import { type RefCallback, useCallback, useEffect, useRef, useState } from "react";
import { match } from "ts-pattern";
import { LOG_EVENT, logger } from "#/lib/logger";

export const SPEEDS = [1, 1.25, 1.5, 2] as const;
const SKIP_S = 5;

export type TPlayer = {
	attach: RefCallback<HTMLAudioElement>;
	playing: boolean;
	time: number;
	duration: number;
	speed: number;
	failed: boolean;
	toggle: () => void;
	seek: (seconds: number, play?: boolean) => void;
	skip: (direction: 1 | -1) => void;
	nextSpeed: () => void;
};

export const usePlayer = (
	fallbackDuration: number,
	onFirstPlay: (position: number) => void,
): TPlayer => {
	const element = useRef<HTMLAudioElement | null>(null);
	const [playing, setPlaying] = useState(false);
	const [time, setTime] = useState(0);
	const [duration, setDuration] = useState(fallbackDuration);
	const [speed, setSpeed] = useState<number>(SPEEDS[0]);
	const [failed, setFailed] = useState(false);
	const frame = useRef(0);

	useEffect((): (() => void) => {
		const tick = (): void => {
			setTime(element.current?.currentTime ?? 0);
			frame.current = window.requestAnimationFrame(tick);
		};
		if (playing) {
			frame.current = window.requestAnimationFrame(tick);
		}
		return (): void => window.cancelAnimationFrame(frame.current);
	}, [playing]);

	const attach = useCallback<RefCallback<HTMLAudioElement>>(
		(audio: HTMLAudioElement | null): void => {
			element.current = audio;
			if (audio === null) {
				return;
			}
			audio.onplay = (): void => setPlaying(true);
			audio.onpause = (): void => setPlaying(false);
			audio.onended = (): void => setPlaying(false);
			audio.ontimeupdate = (): void => setTime(audio.currentTime);
			audio.onloadedmetadata = (): void =>
				setDuration(Number.isFinite(audio.duration) ? audio.duration : fallbackDuration);
			audio.onerror = (): void => {
				setFailed(true);
				logger.warn(LOG_EVENT.AUDIO_FAILED, {});
			};
		},
		[],
	);

	const start = (audio: HTMLAudioElement): void => {
		onFirstPlay(audio.currentTime);
		void audio.play().catch((): void => setPlaying(false));
	};

	return {
		attach,
		playing,
		time,
		duration,
		speed,
		failed,
		toggle: (): void => {
			const audio = element.current;
			if (audio) {
				match(audio.paused)
					.with(true, (): void => start(audio))
					.otherwise((): void => audio.pause());
			}
		},
		seek: (seconds: number, play = false): void => {
			const audio = element.current;
			if (!audio) {
				return;
			}
			audio.currentTime = Math.max(0, Math.min(seconds, duration));
			setTime(audio.currentTime);
			if (play) {
				start(audio);
			}
		},
		skip: (direction: 1 | -1): void => {
			const audio = element.current;
			if (audio) {
				audio.currentTime = Math.max(0, Math.min(audio.currentTime + direction * SKIP_S, duration));
				setTime(audio.currentTime);
			}
		},
		nextSpeed: (): void => {
			const index = A.getIndexBy(SPEEDS, (value: number) => value === speed) ?? 0;
			const next = SPEEDS[(index + 1) % SPEEDS.length];
			setSpeed(next);
			if (element.current) {
				element.current.playbackRate = next;
			}
		},
	};
};
