import { Lock } from "lucide-react";
import type { FC, ReactElement } from "react";
import { CALL_MESSAGE } from "#/messages/call/message";
import { fill } from "#/messages/locale";
import { STATUS_MESSAGE } from "#/messages/status/message";
import type { TPiiKind, TSpeaker } from "#/shared/domain";
import styles from "./badge.module.css";

type TRedactionChipProps = { kind: TPiiKind; checksum: boolean | null };

const CHIP_ICON = 11;

export const RedactionChip: FC<TRedactionChipProps> = (props): ReactElement => {
	const label = STATUS_MESSAGE.PII[props.kind];
	const sentence = fill(CALL_MESSAGE.REDACTED_LABEL, { kind: label });
	const title = props.checksum === false ? STATUS_MESSAGE.CHECKSUM_FAILED : sentence;
	return (
		<span className={styles.chip} title={title}>
			<Lock size={CHIP_ICON} strokeWidth={2.6} aria-hidden="true" />
			<span className="sr-only">{sentence}</span>
			<span aria-hidden="true">{label}</span>
		</span>
	);
};

type TSpeakerTagProps = { speaker: TSpeaker };

export const SpeakerTag: FC<TSpeakerTagProps> = (props): ReactElement => (
	<span className={`${styles.speaker} ${styles[props.speaker] ?? ""}`}>
		{STATUS_MESSAGE.SPEAKER[props.speaker]}
	</span>
);
