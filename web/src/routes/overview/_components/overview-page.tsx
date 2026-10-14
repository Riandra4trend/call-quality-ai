import type { FC, ReactElement } from "react";
import { PageHeader, Panel } from "#/components/panel";
import { ErrorState, LoadingState } from "#/components/states";
import { COMMON_MESSAGE } from "#/messages/common/message";
import { OVERVIEW_MESSAGE } from "#/messages/overview/message";
import { overviewSubtitle, useOverview, worstItems } from "../_hooks/use-overview";
import { AgentTable } from "./agent-table";
import { AttentionList } from "./attention-list";
import { DailyScores, RedactionSummary } from "./daily-and-redactions";
import { FailRateBars } from "./fail-rate-bars";
import { KpiRow } from "./kpi-row";
import styles from "./overview.module.css";
import { ScoreHistogram } from "./score-histogram";

const DEFAULT_PASS = 80;

export const OverviewPage: FC = (): ReactElement => {
	const query = useOverview();
	const data = query.data;
	return (
		<>
			<PageHeader title={OVERVIEW_MESSAGE.TITLE} subtitle={overviewSubtitle(data)} />
			{query.isError ? (
				<Panel>
					<ErrorState error={query.error} onRetry={(): void => void query.refetch()} />
				</Panel>
			) : null}
			{query.isPending ? (
				<Panel title={COMMON_MESSAGE.LOADING}>
					<LoadingState rows={10} />
				</Panel>
			) : null}
			{data ? (
				<>
					<KpiRow overview={data} passScore={data.totals.pass_score ?? DEFAULT_PASS} />
					<div className={styles.row}>
						<ScoreHistogram
							bins={data.histogram}
							spread={data.spread}
							passScore={data.totals.pass_score ?? DEFAULT_PASS}
						/>
						<FailRateBars items={worstItems(data.items)} />
					</div>
					<div className={styles.row}>
						<AgentTable agents={data.agents} />
						<AttentionList calls={data.attention} />
					</div>
					<div className={styles.rowEven}>
						<DailyScores days={data.daily} />
						<RedactionSummary overview={data} />
					</div>
				</>
			) : null}
		</>
	);
};
