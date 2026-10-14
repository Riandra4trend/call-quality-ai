import { A } from "@mobily/ts-belt";
import { Link } from "@tanstack/react-router";
import type { FC, ReactElement } from "react";
import { ScoreMeter } from "#/components/score-meter";
import { CriticalBadge, OutcomeBadge, ReviewBadge } from "#/components/status-badges";
import type { TCallSummary } from "#/lib/api/types";
import { clock, dateTime } from "#/lib/format/time";
import { outcomeTone } from "#/lib/status";
import { CALLS_MESSAGE } from "#/messages/calls/message";
import { fill } from "#/messages/locale";
import { STATUS_MESSAGE } from "#/messages/status/message";
import { ROUTE } from "#/shared/app";
import styles from "./calls.module.css";

type TCallCardsProps = { calls: readonly TCallSummary[]; passMark: number };

export const CallCards: FC<TCallCardsProps> = (props): ReactElement => (
	<ul className={styles.cards}>
		{A.map(props.calls, (call: TCallSummary) => (
			<li key={call.id} className={styles.card}>
				<span className={styles.cardTop}>
					<span className={styles.callCell}>
						<Link to={ROUTE.CALL} params={{ callId: call.id }} className={styles.reference}>
							{call.reference}
						</Link>
						<span className={styles.callType}>{STATUS_MESSAGE.CALL_TYPE[call.call_type]}</span>
					</span>
					<ReviewBadge state={call.review_state} />
				</span>
				<span className={`${styles.muted} tabular`}>
					{fill(CALLS_MESSAGE.CARD_META, {
						agent: call.agent.name,
						time: dateTime(call.started_at),
						duration: clock(call.duration_s),
					})}
				</span>
				<span className={styles.cardTop}>
					<ScoreMeter
						value={call.score}
						passMark={props.passMark}
						tone={outcomeTone(call.outcome)}
					/>
					<span className={styles.badges}>
						<OutcomeBadge outcome={call.outcome} />
						{call.critical_failed ? <CriticalBadge /> : null}
					</span>
				</span>
			</li>
		))}
	</ul>
);
