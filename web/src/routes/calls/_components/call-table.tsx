import { A } from "@mobily/ts-belt";
import { Link } from "@tanstack/react-router";
import { PhoneIncoming, PhoneOutgoing } from "lucide-react";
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
import { DIRECTION } from "#/shared/domain";
import styles from "./calls.module.css";

type TCallTableProps = {
	calls: readonly TCallSummary[];
	titles: Record<string, string>;
	passMark: number;
};

const SHOWN_FLAGS = 2;

type TFailedItemsProps = { ids: readonly string[]; titles: Record<string, string> };

const FailedItems: FC<TFailedItemsProps> = (props): ReactElement => (
	<span className={styles.flags}>
		{A.isEmpty(props.ids) ? <span className={styles.muted}>{CALLS_MESSAGE.FLAGS_NONE}</span> : null}
		{A.map(A.take(props.ids, SHOWN_FLAGS), (id: string) => (
			<span key={id} className={styles.flag}>
				{props.titles[id] ?? id}
			</span>
		))}
		{props.ids.length > SHOWN_FLAGS ? (
			<span className={styles.more}>
				{fill(CALLS_MESSAGE.FLAGS_MORE, { count: props.ids.length - SHOWN_FLAGS })}
			</span>
		) : null}
	</span>
);

type TCallCellProps = { call: TCallSummary };

const CallCell: FC<TCallCellProps> = (props): ReactElement => {
	const Icon = props.call.direction === DIRECTION.INBOUND ? PhoneIncoming : PhoneOutgoing;
	return (
		<span className={styles.callCell}>
			<Link
				to={ROUTE.CALL}
				params={{ callId: props.call.id }}
				className={styles.reference}
				aria-label={fill(CALLS_MESSAGE.OPEN, { reference: props.call.reference })}
			>
				{props.call.reference}
			</Link>
			<span className={styles.callType}>
				<Icon size={13} aria-label={STATUS_MESSAGE.DIRECTION[props.call.direction]} />
				{STATUS_MESSAGE.CALL_TYPE[props.call.call_type]}
			</span>
		</span>
	);
};

export const CallTable: FC<TCallTableProps> = (props): ReactElement => (
	<div className={styles.tableWrap}>
		<table className={styles.table} aria-label={CALLS_MESSAGE.TABLE_LABEL}>
			<thead>
				<tr>
					<th scope="col">{CALLS_MESSAGE.COLUMN_CALL}</th>
					<th scope="col">{CALLS_MESSAGE.COLUMN_AGENT}</th>
					<th scope="col">{CALLS_MESSAGE.COLUMN_STARTED}</th>
					<th scope="col" className={styles.numeric}>
						{CALLS_MESSAGE.COLUMN_DURATION}
					</th>
					<th scope="col">{CALLS_MESSAGE.COLUMN_SCORE}</th>
					<th scope="col">{CALLS_MESSAGE.COLUMN_FLAGS}</th>
					<th scope="col">{CALLS_MESSAGE.COLUMN_REVIEW}</th>
				</tr>
			</thead>
			<tbody>
				{A.map(props.calls, (call: TCallSummary) => (
					<tr key={call.id}>
						<td>
							<CallCell call={call} />
						</td>
						<td>
							<span className={styles.agent}>{call.agent.name}</span>
							<span className={styles.muted}>{call.agent.team}</span>
						</td>
						<td className="tabular">{dateTime(call.started_at)}</td>
						<td className={`${styles.numeric} tabular`}>{clock(call.duration_s)}</td>
						<td>
							<span className={styles.scoreCell}>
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
						</td>
						<td>
							<FailedItems ids={call.failed_items} titles={props.titles} />
						</td>
						<td>
							<ReviewBadge state={call.review_state} />
						</td>
					</tr>
				))}
			</tbody>
		</table>
	</div>
);
