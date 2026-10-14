import type { FC, ReactElement } from "react";
import { score } from "#/lib/format/number";
import type { TTone } from "#/lib/status";
import styles from "./score-meter.module.css";

type TScoreMeterProps = { value: number | null; passMark: number; tone: TTone; large?: boolean };

const SCORE_MAX = 100;

export const ScoreMeter: FC<TScoreMeterProps> = (props): ReactElement => {
	const width = Math.max(0, Math.min(SCORE_MAX, props.value ?? 0));
	return (
		<span className={`${styles.meter} ${props.large ? styles.large : ""}`}>
			<span className={`${styles.value} tabular`}>{score(props.value)}</span>
			<span className={styles.track} aria-hidden="true">
				<span className={`${styles.fill} ${styles[props.tone]}`} style={{ width: `${width}%` }} />
				<span className={styles.mark} style={{ left: `${props.passMark}%` }} />
			</span>
		</span>
	);
};
