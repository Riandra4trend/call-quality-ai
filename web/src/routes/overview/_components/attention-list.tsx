import { A } from "@mobily/ts-belt";
import { Link } from "@tanstack/react-router";
import { PartyPopper } from "lucide-react";
import type { FC, ReactElement } from "react";
import { Panel } from "#/components/panel";
import { EmptyState } from "#/components/states";
import { CriticalBadge, ReviewBadge } from "#/components/status-badges";
import type { TCallSummary } from "#/lib/api/types";
import { score } from "#/lib/format/number";
import { dateTime } from "#/lib/format/time";
import { fill } from "#/messages/locale";
import { OVERVIEW_MESSAGE } from "#/messages/overview/message";
import { STATUS_MESSAGE } from "#/messages/status/message";
import { ROUTE } from "#/shared/app";
import { REVIEW_STATE } from "#/shared/domain";
import styles from "./overview.module.css";

type TAttentionProps = { calls: readonly TCallSummary[] };

export const AttentionList: FC<TAttentionProps> = (props): ReactElement => (
	<Panel
		title={OVERVIEW_MESSAGE.ATTENTION_TITLE}
		caption={OVERVIEW_MESSAGE.ATTENTION_CAPTION}
		flush
	>
		{A.isEmpty(props.calls) ? (
			<EmptyState
				icon={PartyPopper}
				title={OVERVIEW_MESSAGE.ATTENTION_TITLE}
				body={OVERVIEW_MESSAGE.ATTENTION_EMPTY}
			/>
		) : (
			<ul className={styles.list}>
				{A.map(props.calls, (call: TCallSummary) => (
					<li key={call.id}>
						<Link to={ROUTE.CALL} params={{ callId: call.id }} className={styles.attention}>
							<span className={styles.attentionTitle}>
								{call.reference}
								<span className={styles.score}>{score(call.score)}</span>
							</span>
							<span className={styles.attentionBadges}>
								{call.critical_failed ? <CriticalBadge /> : null}
								{call.review_state === REVIEW_STATE.PENDING ? (
									<ReviewBadge state={call.review_state} />
								) : null}
							</span>
							<span className={styles.attentionMeta}>
								{fill(OVERVIEW_MESSAGE.ATTENTION_META, {
									type: STATUS_MESSAGE.CALL_TYPE[call.call_type],
									agent: call.agent.name,
									time: dateTime(call.started_at),
								})}
							</span>
						</Link>
					</li>
				))}
			</ul>
		)}
		<Link to={ROUTE.CALLS} className={styles.seeAll}>
			{OVERVIEW_MESSAGE.SEE_ALL}
		</Link>
	</Panel>
);
