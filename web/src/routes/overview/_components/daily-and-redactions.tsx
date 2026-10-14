import { A, D } from "@mobily/ts-belt";
import { Lock, Radio } from "lucide-react";
import type { FC, ReactElement } from "react";
import { Panel } from "#/components/panel";
import type { TDay, TOverview } from "#/lib/api/insight-types";
import { integer, score } from "#/lib/format/number";
import { dateLabel } from "#/lib/format/time";
import { fill } from "#/messages/locale";
import { OVERVIEW_MESSAGE } from "#/messages/overview/message";
import { STATUS_MESSAGE } from "#/messages/status/message";
import type { TLayout, TPiiKind } from "#/shared/domain";
import styles from "./overview.module.css";

type TDailyProps = { days: readonly TDay[] };

const SCORE_MAX = 100;

export const DailyScores: FC<TDailyProps> = (props): ReactElement => (
	<Panel title={OVERVIEW_MESSAGE.DAILY_TITLE} caption={OVERVIEW_MESSAGE.DAILY_CAPTION}>
		<ul className={styles.bars}>
			{A.map(props.days, (entry: TDay) => (
				<li key={entry.day} className={styles.barRow}>
					<span className={styles.barLabel}>
						{fill(OVERVIEW_MESSAGE.DAILY_ROW, { day: dateLabel(entry.day), calls: entry.calls })}
					</span>
					<span className={styles.barTrack}>
						<span
							className={styles.barFill}
							style={{ width: `${((entry.average_score ?? 0) / SCORE_MAX) * 100}%` }}
						/>
					</span>
					<span className={`${styles.barValue} tabular`}>{score(entry.average_score)}</span>
				</li>
			))}
		</ul>
	</Panel>
);

type TCountsProps = { overview: TOverview };

export const RedactionSummary: FC<TCountsProps> = (props): ReactElement => (
	<Panel title={OVERVIEW_MESSAGE.REDACTIONS_TITLE}>
		<div className={styles.stack}>
			<div className={styles.chips}>
				{A.map(D.toPairs(props.overview.redactions), ([kind, count]) => (
					<span key={kind} className={styles.countChip}>
						<Lock size={13} aria-hidden="true" />
						{STATUS_MESSAGE.PII[kind as TPiiKind]}
						<span className={styles.countValue}>{integer(count ?? 0)}</span>
					</span>
				))}
			</div>
			<div>
				<p className={styles.muted}>{OVERVIEW_MESSAGE.LAYOUTS_TITLE}</p>
				<div className={styles.chips}>
					{A.map(D.toPairs(props.overview.layouts), ([layout, count]) => (
						<span
							key={layout}
							className={styles.countChip}
							title={STATUS_MESSAGE.LAYOUT_LONG[layout as TLayout]}
						>
							<Radio size={13} aria-hidden="true" />
							{STATUS_MESSAGE.LAYOUT[layout as TLayout]}
							<span className={styles.countValue}>{integer(count ?? 0)}</span>
						</span>
					))}
				</div>
			</div>
		</div>
	</Panel>
);
