import { A } from "@mobily/ts-belt";
import type { FC, ReactElement } from "react";
import { DecisionBadge } from "#/components/status-badges";
import type { TItemAgreement } from "#/lib/api/types";
import { integer, kappa, percent } from "#/lib/format/number";
import { CALIBRATION_MESSAGE } from "#/messages/calibration/message";
import { fill } from "#/messages/locale";
import { REASON_MESSAGE } from "#/messages/reason/message";
import { AUTOMATE_AT, kappaWidth, SUGGEST_AT } from "../_hooks/use-calibration";
import styles from "./calibration.module.css";

type TKappaTableProps = { items: readonly TItemAgreement[] };

type TKappaBarProps = { value: number | null };

const TABLE_DIGITS = 3;

const KappaBar: FC<TKappaBarProps> = (props): ReactElement => (
	<span
		className={styles.kappaCell}
		title={fill(CALIBRATION_MESSAGE.KAPPA_BAR, { value: kappa(props.value) })}
	>
		<span className={styles.kappaValue}>{kappa(props.value, TABLE_DIGITS)}</span>
		<span className={styles.kappaTrack} aria-hidden="true">
			<span className={styles.kappaFill} style={{ width: kappaWidth(props.value) }} />
			<span className={styles.threshold} style={{ left: kappaWidth(SUGGEST_AT) }} />
			<span className={styles.threshold} style={{ left: kappaWidth(AUTOMATE_AT) }} />
		</span>
	</span>
);

export const KappaTable: FC<TKappaTableProps> = (props): ReactElement => (
	<div className={styles.scroll}>
		<table className={styles.table}>
			<thead>
				<tr>
					<th scope="col">{CALIBRATION_MESSAGE.ITEM}</th>
					<th scope="col" className={styles.numeric}>
						{CALIBRATION_MESSAGE.COMPARED}
					</th>
					<th scope="col">{CALIBRATION_MESSAGE.KAPPA}</th>
					<th scope="col" className={styles.numeric}>
						{CALIBRATION_MESSAGE.AGREEMENT}
					</th>
					<th scope="col" className={styles.numeric}>
						{CALIBRATION_MESSAGE.ENGINE_FAILS}
					</th>
					<th scope="col" className={styles.numeric}>
						{CALIBRATION_MESSAGE.HUMAN_FAILS}
					</th>
					<th scope="col" className={styles.numeric}>
						{CALIBRATION_MESSAGE.DEFERRED}
					</th>
					<th scope="col">{CALIBRATION_MESSAGE.DECISION}</th>
				</tr>
			</thead>
			<tbody>
				{A.map(props.items, (item: TItemAgreement) => (
					<tr key={item.item_id}>
						<td className={styles.item}>
							{item.title}
							<br />
							<span className={styles.band}>{REASON_MESSAGE.KAPPA_BAND[item.band]}</span>
						</td>
						<td className={styles.numeric}>{integer(item.n)}</td>
						<td>
							<KappaBar value={item.kappa} />
						</td>
						<td className={styles.numeric}>{percent(item.observed, 1)}</td>
						<td className={styles.numeric}>{integer(item.engine_fail)}</td>
						<td className={styles.numeric}>{integer(item.human_fail)}</td>
						<td className={styles.numeric}>{integer(item.deferred)}</td>
						<td>
							<DecisionBadge decision={item.decision} />
						</td>
					</tr>
				))}
			</tbody>
		</table>
	</div>
);
