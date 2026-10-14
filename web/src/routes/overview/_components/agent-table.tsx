import { A } from "@mobily/ts-belt";
import type { FC, ReactElement } from "react";
import { Panel } from "#/components/panel";
import type { TAgentRow } from "#/lib/api/insight-types";
import { integer, percent, score } from "#/lib/format/number";
import { OVERVIEW_MESSAGE } from "#/messages/overview/message";
import styles from "./overview.module.css";

type TAgentTableProps = { agents: readonly TAgentRow[] };

export const AgentTable: FC<TAgentTableProps> = (props): ReactElement => (
	<Panel title={OVERVIEW_MESSAGE.AGENTS_TITLE} flush>
		<div className={styles.scroll}>
			<table className={styles.table}>
				<thead>
					<tr>
						<th scope="col">{OVERVIEW_MESSAGE.AGENT}</th>
						<th scope="col">{OVERVIEW_MESSAGE.TEAM}</th>
						<th scope="col" className={styles.numeric}>
							{OVERVIEW_MESSAGE.CALLS}
						</th>
						<th scope="col" className={styles.numeric}>
							{OVERVIEW_MESSAGE.AVERAGE}
						</th>
						<th scope="col" className={styles.numeric}>
							{OVERVIEW_MESSAGE.PASS_RATE}
						</th>
						<th scope="col" className={styles.numeric}>
							{OVERVIEW_MESSAGE.CRITICAL}
						</th>
					</tr>
				</thead>
				<tbody>
					{A.map(props.agents, (agent: TAgentRow) => (
						<tr key={agent.agent_id}>
							<td className={styles.agentName}>{agent.name}</td>
							<td className={styles.muted}>{agent.team}</td>
							<td className={styles.numeric}>{integer(agent.calls)}</td>
							<td className={styles.numeric}>{score(agent.average_score)}</td>
							<td className={styles.numeric}>{percent(agent.pass_rate)}</td>
							<td className={styles.numeric}>{integer(agent.critical_calls)}</td>
						</tr>
					))}
				</tbody>
			</table>
		</div>
	</Panel>
);
