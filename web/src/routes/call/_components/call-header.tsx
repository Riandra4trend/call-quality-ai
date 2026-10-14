import { A } from "@mobily/ts-belt";
import { CheckCheck, Undo2 } from "lucide-react";
import type { FC, ReactElement } from "react";
import { BUTTON_KIND, Button } from "#/components/button";
import { ScoreMeter } from "#/components/score-meter";
import { CriticalBadge, OutcomeBadge, ReviewBadge } from "#/components/status-badges";
import type { TCallDetail } from "#/lib/api/types";
import { outcomeTone } from "#/lib/status";
import { CALL_MESSAGE } from "#/messages/call/message";
import { fill } from "#/messages/locale";
import { STATUS_MESSAGE } from "#/messages/status/message";
import { REVIEW_STATE } from "#/shared/domain";
import { headerMeta, scoreHint, type TMeta } from "../_hooks/call-summary";
import styles from "./call.module.css";

type TCallHeaderProps = { call: TCallDetail; busy: boolean; onReview: (reopen: boolean) => void };

export const CallHeader: FC<TCallHeaderProps> = (props): ReactElement => {
	const call = props.call;
	const reviewed = call.review_state === REVIEW_STATE.REVIEWED;
	const ReviewIcon = reviewed ? Undo2 : CheckCheck;
	return (
		<div className={styles.header}>
			<div>
				<div className={styles.titleRow}>
					<h1 className={styles.reference}>{call.reference}</h1>
					<OutcomeBadge outcome={call.outcome} />
					{call.critical_failed ? <CriticalBadge /> : null}
					<ReviewBadge state={call.review_state} />
				</div>
				<p className={styles.callType}>
					{fill(CALL_MESSAGE.TYPE_VALUE, {
						direction: STATUS_MESSAGE.DIRECTION[call.direction],
						type: STATUS_MESSAGE.CALL_TYPE[call.call_type],
					})}
				</p>
				<dl className={styles.meta}>
					{A.map(headerMeta(call), (item: TMeta) => (
						<div key={item.label} className={styles.metaItem}>
							<dt className={styles.metaLabel}>{item.label}</dt>
							<dd className={styles.metaValue} title={item.title}>
								{item.value}
							</dd>
						</div>
					))}
				</dl>
			</div>
			<div className={styles.scoreBlock}>
				<span className={styles.scoreLabel}>{CALL_MESSAGE.SCORE}</span>
				<ScoreMeter
					value={call.score}
					passMark={call.pass_score}
					tone={outcomeTone(call.outcome)}
					large
				/>
				<span className={styles.scoreHint}>{scoreHint(call)}</span>
				<Button
					kind={reviewed ? BUTTON_KIND.DEFAULT : BUTTON_KIND.PRIMARY}
					disabled={props.busy}
					onClick={(): void => props.onReview(reviewed)}
				>
					<ReviewIcon size={16} aria-hidden="true" />
					{reviewed ? CALL_MESSAGE.REOPEN : CALL_MESSAGE.COMPLETE}
				</Button>
			</div>
		</div>
	);
};
