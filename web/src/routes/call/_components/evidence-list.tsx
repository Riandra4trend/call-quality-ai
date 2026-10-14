import { A } from "@mobily/ts-belt";
import { Play } from "lucide-react";
import type { FC, ReactElement } from "react";
import { match } from "ts-pattern";
import { SpeakerTag } from "#/components/transcript-marks";
import type { TEvidence, TLine } from "#/lib/api/types";
import { clock } from "#/lib/format/time";
import { lineSegments, SEGMENT, type TSegment } from "#/lib/transcript/segments";
import { CALL_MESSAGE } from "#/messages/call/message";
import { fill } from "#/messages/locale";
import { REASON_MESSAGE } from "#/messages/reason/message";
import { STATUS_MESSAGE } from "#/messages/status/message";
import styles from "./scorecard.module.css";

type TEvidenceListProps = {
	evidence: readonly TEvidence[];
	lines: Record<string, TLine>;
	onPlay: (evidence: TEvidence) => void;
};

type TQuotePartProps = { segment: TSegment };

const QuotePart: FC<TQuotePartProps> = (props): ReactElement =>
	match(props.segment)
		.with(
			{ kind: SEGMENT.REDACTION },
			(segment): ReactElement => <strong>{STATUS_MESSAGE.PII[segment.redaction.kind]}</strong>,
		)
		.with({ kind: SEGMENT.HIGHLIGHT }, (segment): ReactElement => <mark>{segment.text}</mark>)
		.with({ kind: SEGMENT.TEXT }, (segment): ReactElement => <span>{segment.text}</span>)
		.exhaustive();

type TQuoteTextProps = { evidence: TEvidence; line: TLine | undefined };

const QuoteText: FC<TQuoteTextProps> = (props): ReactElement => (
	<span className={styles.quote}>
		{props.line === undefined
			? props.evidence.quote
			: A.map(lineSegments(props.line, props.evidence.highlight), (segment: TSegment) => (
					<QuotePart key={segment.start} segment={segment} />
				))}
	</span>
);

export const EvidenceList: FC<TEvidenceListProps> = (props): ReactElement => (
	<ul className={styles.evidence}>
		{A.map(props.evidence, (evidence: TEvidence) => (
			<li key={`${evidence.note}-${evidence.start_s}-${evidence.line_id ?? ""}`}>
				<button
					type="button"
					className={styles.evidenceButton}
					title={fill(CALL_MESSAGE.EVIDENCE_AT, { time: clock(evidence.start_s) })}
					onClick={(): void => props.onPlay(evidence)}
				>
					<span className={styles.evidenceTime}>
						<Play size={12} aria-hidden="true" />
						{clock(evidence.start_s)}
					</span>
					<span className={styles.evidenceNote}>
						{REASON_MESSAGE.EVIDENCE[evidence.note]}
						{evidence.speaker ? <SpeakerTag speaker={evidence.speaker} /> : null}
					</span>
					{evidence.quote ? (
						<QuoteText
							evidence={evidence}
							line={evidence.line_id ? props.lines[evidence.line_id] : undefined}
						/>
					) : null}
				</button>
			</li>
		))}
	</ul>
);
