import { A } from "@mobily/ts-belt";
import { Table2 } from "lucide-react";
import type { FC, ReactElement } from "react";
import { COMMON_MESSAGE } from "#/messages/common/message";
import { BUTTON_KIND, Button } from "./button";
import styles from "./chart.module.css";

export type TTooltip = { left: string; top: string; value: string; label: string };

type TChartTooltipProps = { tooltip: TTooltip | null };

export const ChartTooltip: FC<TChartTooltipProps> = (props): ReactElement => (
	<div
		className={styles.tooltip}
		hidden={props.tooltip === null}
		style={{ left: props.tooltip?.left, top: props.tooltip?.top }}
		role="status"
	>
		<span className={styles.tooltipValue}>{props.tooltip?.value}</span>
		{props.tooltip?.label}
	</div>
);

type TTableToggleProps = { showing: boolean; onToggle: () => void };

export const TableToggle: FC<TTableToggleProps> = (props): ReactElement => (
	<Button
		kind={BUTTON_KIND.GHOST}
		small
		className={styles.toggle}
		onClick={props.onToggle}
		aria-pressed={props.showing}
	>
		<Table2 size={14} aria-hidden="true" />
		{props.showing ? COMMON_MESSAGE.SHOW_CHART : COMMON_MESSAGE.SHOW_TABLE}
	</Button>
);

export type TTableRow = { key: string; label: string; value: string };

type TChartTableProps = {
	caption: string;
	labelHeading: string;
	valueHeading: string;
	rows: readonly TTableRow[];
};

export const ChartTable: FC<TChartTableProps> = (props): ReactElement => (
	<table className={styles.table}>
		<caption className="sr-only">{props.caption}</caption>
		<thead>
			<tr>
				<th scope="col">{props.labelHeading}</th>
				<th scope="col">{props.valueHeading}</th>
			</tr>
		</thead>
		<tbody>
			{A.map(props.rows, (row: TTableRow) => (
				<tr key={row.key}>
					<td>{row.label}</td>
					<td>{row.value}</td>
				</tr>
			))}
		</tbody>
	</table>
);
