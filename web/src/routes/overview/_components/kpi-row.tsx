import { Gauge, Hourglass, Lock, PhoneCall, ShieldAlert, Trophy } from "lucide-react";
import type { FC, ReactElement } from "react";
import { KpiTile } from "#/components/panel";
import type { TOverview } from "#/lib/api/insight-types";
import { hours, integer, percent, score } from "#/lib/format/number";
import { TONE } from "#/lib/status";
import { fill } from "#/messages/locale";
import { OVERVIEW_MESSAGE } from "#/messages/overview/message";
import { failedCalls } from "../_hooks/use-overview";
import styles from "./overview.module.css";

type TKpiRowProps = { overview: TOverview; passScore: number };

export const KpiRow: FC<TKpiRowProps> = (props): ReactElement => {
	const totals = props.overview.totals;
	return (
		<div className={styles.kpis}>
			<KpiTile
				icon={PhoneCall}
				label={OVERVIEW_MESSAGE.KPI_CALLS}
				value={integer(totals.calls)}
				hint={fill(OVERVIEW_MESSAGE.KPI_CALLS_HINT, { hours: hours(totals.audio_hours) })}
			/>
			<KpiTile
				icon={Gauge}
				label={OVERVIEW_MESSAGE.KPI_SCORE}
				value={score(totals.average_score)}
				hint={fill(OVERVIEW_MESSAGE.KPI_SCORE_HINT, { score: props.passScore })}
			/>
			<KpiTile
				icon={Trophy}
				label={OVERVIEW_MESSAGE.KPI_PASS}
				value={percent(totals.pass_rate)}
				hint={fill(OVERVIEW_MESSAGE.KPI_PASS_HINT, { count: failedCalls(props.overview) })}
			/>
			<KpiTile
				icon={ShieldAlert}
				tone={TONE.FLAG}
				label={OVERVIEW_MESSAGE.KPI_CRITICAL}
				value={integer(totals.critical_calls)}
				hint={OVERVIEW_MESSAGE.KPI_CRITICAL_HINT}
			/>
			<KpiTile
				icon={Hourglass}
				tone={TONE.ATTENTION}
				label={OVERVIEW_MESSAGE.KPI_PENDING}
				value={integer(totals.pending_review)}
				hint={fill(OVERVIEW_MESSAGE.KPI_PENDING_HINT, { count: totals.reviewed })}
			/>
			<KpiTile
				icon={Lock}
				label={OVERVIEW_MESSAGE.KPI_REDACTED}
				value={integer(totals.redactions)}
				hint={OVERVIEW_MESSAGE.KPI_REDACTED_HINT}
			/>
		</div>
	);
};
