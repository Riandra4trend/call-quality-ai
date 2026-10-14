import { CircleCheck, Info, Scale, Sigma } from "lucide-react";
import type { FC, ReactElement } from "react";
import { KpiTile, PageHeader, Panel } from "#/components/panel";
import { ErrorState, LoadingState } from "#/components/states";
import { integer, percent } from "#/lib/format/number";
import { dateTime } from "#/lib/format/time";
import { CALIBRATION_MESSAGE } from "#/messages/calibration/message";
import { COMMON_MESSAGE } from "#/messages/common/message";
import { fill } from "#/messages/locale";
import { automatedCount, kappaLabel, useCalibration } from "../_hooks/use-calibration";
import styles from "./calibration.module.css";
import { KappaTable } from "./kappa-table";

export const CalibrationPage: FC = (): ReactElement => {
	const query = useCalibration();
	const data = query.data;
	return (
		<>
			<PageHeader
				title={CALIBRATION_MESSAGE.TITLE}
				subtitle={
					data
						? fill(CALIBRATION_MESSAGE.SUBTITLE, {
								calls: integer(data.calls),
								rubric: fill(CALIBRATION_MESSAGE.RUBRIC_VALUE, {
									id: data.rubric_id,
									version: data.rubric_version,
								}),
							})
						: undefined
				}
			/>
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
					<p className={styles.honesty}>
						<Info size={16} aria-hidden="true" />
						{CALIBRATION_MESSAGE.HONESTY}
					</p>
					<div className={styles.kpis}>
						<KpiTile
							icon={Scale}
							label={CALIBRATION_MESSAGE.OUTCOME_TITLE}
							value={kappaLabel(data.outcome)}
							hint={fill(CALIBRATION_MESSAGE.OUTCOME_HINT, {
								agreement: percent(data.outcome.observed, 1),
							})}
						/>
						<KpiTile
							icon={Sigma}
							label={CALIBRATION_MESSAGE.BANDS_TITLE}
							value={kappaLabel(data.score_bands)}
							hint={fill(CALIBRATION_MESSAGE.BANDS_HINT, {
								agreement: percent(data.score_bands.observed, 1),
							})}
						/>
						<KpiTile
							icon={CircleCheck}
							label={CALIBRATION_MESSAGE.AUTOMATED_TITLE}
							value={fill(COMMON_MESSAGE.OF, {
								value: automatedCount(data.items),
								total: data.items.length,
							})}
							hint={CALIBRATION_MESSAGE.AUTOMATED_HINT}
						/>
					</div>
					<div className={styles.layout}>
						<Panel
							title={CALIBRATION_MESSAGE.ITEMS_TITLE}
							caption={CALIBRATION_MESSAGE.ITEMS_CAPTION}
							flush
						>
							<KappaTable items={data.items} />
						</Panel>
						<Panel
							title={CALIBRATION_MESSAGE.EXPLAIN_TITLE}
							caption={fill(CALIBRATION_MESSAGE.RUN_AT, { time: dateTime(data.created_at) })}
						>
							<div className={styles.explain}>
								<p>{CALIBRATION_MESSAGE.EXPLAIN_KAPPA}</p>
								<p>{CALIBRATION_MESSAGE.EXPLAIN_UNDEFINED}</p>
								<p>{CALIBRATION_MESSAGE.EXPLAIN_DEFERRED}</p>
							</div>
						</Panel>
					</div>
				</>
			) : null}
		</>
	);
};
