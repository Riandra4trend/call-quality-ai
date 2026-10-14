import { A } from "@mobily/ts-belt";
import { TriangleAlert } from "lucide-react";
import type { FC, ReactElement } from "react";
import { match } from "ts-pattern";
import { RedactionChip, SpeakerTag } from "#/components/transcript-marks";
import type { TLine } from "#/lib/api/types";
import { preciseClock } from "#/lib/format/time";
import { lineSegments, SEGMENT, type TSegment } from "#/lib/transcript/segments";
import { CALL_MESSAGE } from "#/messages/call/message";
import { fill } from "#/messages/locale";
import type { TFocus } from "../_hooks/use-call-view";
import { type TRegister, useLineScroll } from "../_hooks/use-line-scroll";
import styles from "./transcript.module.css";

type TTranscriptProps = {
	lines: readonly TLine[];
	activeId: string | null;
	focus: TFocus;
	onPlayFrom: (line: TLine) => void;
};

type TSegmentProps = { segment: TSegment };

type TLineProps = {
	line: TLine;
	active: boolean;
	highlight: [number, number] | null;
	focused: boolean;
	register: TRegister;
	onPlayFrom: (line: TLine) => void;
};

const LOW_CONFIDENCE = 0.6;

const Segment: FC<TSegmentProps> = (props): ReactElement =>
	match(props.segment)
		.with(
			{ kind: SEGMENT.REDACTION },
			(segment): ReactElement => (
				<RedactionChip kind={segment.redaction.kind} checksum={segment.redaction.checksum} />
			),
		)
		.with(
			{ kind: SEGMENT.HIGHLIGHT },
			(segment): ReactElement => <mark className={styles.highlight}>{segment.text}</mark>,
		)
		.with({ kind: SEGMENT.TEXT }, (segment): ReactElement => <span>{segment.text}</span>)
		.exhaustive();

const TranscriptLine: FC<TLineProps> = (props): ReactElement => {
	const line = props.line;
	const classes = [
		styles.line,
		styles[line.speaker],
		props.active ? styles.active : "",
		props.focused ? styles.focused : "",
	];
	return (
		<li className={A.join(classes, " ")} ref={props.register(line.id)}>
			<button
				type="button"
				className={styles.time}
				aria-label={fill(CALL_MESSAGE.LINE_TIME, { time: preciseClock(line.start_s) })}
				onClick={(): void => props.onPlayFrom(line)}
			>
				{preciseClock(line.start_s)}
			</button>
			<div className={styles.content}>
				<span className={styles.head}>
					<SpeakerTag speaker={line.speaker} />
					{line.confidence < LOW_CONFIDENCE ? (
						<span className={styles.lowConfidence}>
							<TriangleAlert size={12} aria-hidden="true" />
							{CALL_MESSAGE.LOW_CONFIDENCE}
						</span>
					) : null}
				</span>
				<p className={styles.text}>
					{A.map(lineSegments(line, props.highlight), (segment: TSegment) => (
						<Segment key={segment.start} segment={segment} />
					))}
				</p>
			</div>
		</li>
	);
};

export const Transcript: FC<TTranscriptProps> = (props): ReactElement => {
	const scroll = useLineScroll(props.focus.lineId ?? props.activeId, props.focus.key);
	return (
		<>
			<p className={styles.hint}>{CALL_MESSAGE.TRANSCRIPT_HINT}</p>
			<div className={styles.scroll} ref={scroll.container}>
				<ol className={styles.list}>
					{A.map(props.lines, (line: TLine) => {
						const focused = props.focus.lineId === line.id;
						return (
							<TranscriptLine
								key={line.id}
								line={line}
								active={line.id === props.activeId}
								focused={focused}
								highlight={focused ? props.focus.highlight : null}
								register={scroll.register}
								onPlayFrom={props.onPlayFrom}
							/>
						);
					})}
				</ol>
			</div>
		</>
	);
};
