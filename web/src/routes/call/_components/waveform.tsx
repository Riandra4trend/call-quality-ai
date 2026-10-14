import { A } from "@mobily/ts-belt";
import { Flag, Lock } from "lucide-react";
import type { FC, KeyboardEvent, MouseEvent, ReactElement } from "react";
import { match } from "ts-pattern";
import { clock } from "#/lib/format/time";
import { leadIn } from "#/lib/transcript/timeline";
import { fill } from "#/messages/locale";
import { PLAYER_MESSAGE } from "#/messages/player/message";
import { STATUS_MESSAGE } from "#/messages/status/message";
import {
	type TBand,
	type TLaneView,
	type TPlacedFlag,
	type TWaveformView,
	WAVE,
} from "../_hooks/use-waveform-view";
import styles from "./player.module.css";

type TWaveformProps = {
	view: TWaveformView;
	time: number;
	duration: number;
	onSeek: (seconds: number, play?: boolean) => void;
	onSkip: (direction: 1 | -1) => void;
};

const HATCH_ID = "redacted-hatch";
const KEY = { LEFT: "ArrowLeft", RIGHT: "ArrowRight" } as const;

const onKey = (props: TWaveformProps, event: KeyboardEvent<HTMLDivElement>): void =>
	match(event.key)
		.with(KEY.LEFT, (): void => props.onSkip(-1))
		.with(KEY.RIGHT, (): void => props.onSkip(1))
		.otherwise((): void => undefined);

type TFlagButtonProps = { flag: TPlacedFlag; onSeek: TWaveformProps["onSeek"] };

const FlagButton: FC<TFlagButtonProps> = (props): ReactElement => {
	const label = fill(PLAYER_MESSAGE.FLAG_MARK, {
		item: props.flag.title,
		time: clock(props.flag.at),
	});
	return (
		<button
			type="button"
			className={styles.flagMark}
			style={{ left: props.flag.left }}
			title={label}
			aria-label={label}
			onClick={(): void => props.onSeek(leadIn(props.flag.at), true)}
		>
			<Flag size={11} strokeWidth={2.6} aria-hidden="true" />
		</button>
	);
};

export const Waveform: FC<TWaveformProps> = (props): ReactElement => {
	const view = props.view;
	return (
		<div className={styles.wave}>
			<span className={styles.trackLabel}>
				<Flag size={12} aria-hidden="true" />
				{PLAYER_MESSAGE.FLAGS_TRACK}
			</span>
			<div className={styles.flagTrack}>
				{A.map(view.flags, (flag: TPlacedFlag) => (
					<FlagButton key={`${flag.itemId}-${flag.at}`} flag={flag} onSeek={props.onSeek} />
				))}
			</div>
			<span className={styles.laneLabels}>
				{A.map(view.lanes, (lane: TLaneView) => (
					<span key={lane.speaker} className={styles.laneLabel}>
						<span className={`${styles.swatch} ${styles[lane.speaker]}`} />
						{STATUS_MESSAGE.SPEAKER[lane.speaker]}
					</span>
				))}
			</span>
			<div
				className={styles.lanes}
				role="slider"
				tabIndex={0}
				aria-label={PLAYER_MESSAGE.WAVEFORM}
				aria-valuemin={0}
				aria-valuemax={Math.round(props.duration)}
				aria-valuenow={Math.round(props.time)}
				aria-valuetext={fill(PLAYER_MESSAGE.POSITION, {
					current: clock(props.time),
					total: clock(props.duration),
				})}
				onClick={(event: MouseEvent<HTMLDivElement>): void =>
					props.onSeek(view.seekFromClick(event))
				}
				onKeyDown={(event: KeyboardEvent<HTMLDivElement>): void => onKey(props, event)}
			>
				<svg
					viewBox={`0 0 ${WAVE.WIDTH} ${view.height}`}
					height={view.height}
					preserveAspectRatio="none"
					aria-hidden="true"
				>
					<defs>
						<pattern
							id={HATCH_ID}
							width="6"
							height="6"
							patternUnits="userSpaceOnUse"
							patternTransform="rotate(45)"
						>
							<rect className={styles.hatchBack} width="6" height="6" />
							<line className={styles.hatchLine} x1="0" y1="0" x2="0" y2="6" />
						</pattern>
					</defs>
					<rect className={styles.played} x={0} y={0} width={view.playheadX} height={view.height} />
					{A.map(view.bands, (band: TBand) => (
						<rect
							key={band.key}
							fill={`url(#${HATCH_ID})`}
							x={band.x}
							y={0}
							width={band.width}
							height={view.height}
						/>
					))}
					{A.map(view.lanes, (lane: TLaneView) => (
						<path key={lane.speaker} className={styles[`${lane.speaker}Wave`]} d={lane.path} />
					))}
					<line
						className={styles.playhead}
						x1={view.playheadX}
						x2={view.playheadX}
						y1={0}
						y2={view.height}
						vectorEffect="non-scaling-stroke"
					/>
				</svg>
			</div>
			<span className={styles.trackLabel}>
				<Lock size={12} aria-hidden="true" />
				{PLAYER_MESSAGE.REDACTED_TRACK}
			</span>
			<div className={styles.redactTrack}>
				{A.map(view.bands, (band: TBand) => (
					<span
						key={band.key}
						className={styles.redactSpan}
						style={{ left: band.left, width: band.size }}
					/>
				))}
			</div>
		</div>
	);
};
