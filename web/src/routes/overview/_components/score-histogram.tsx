import { A } from "@mobily/ts-belt";
import { type FC, type ReactElement, useState } from "react";
import styles from "#/components/chart.module.css";
import { ChartTable, ChartTooltip, TableToggle, type TTooltip } from "#/components/chart-parts";
import { Panel } from "#/components/panel";
import type { THistogramBin, TSpread } from "#/lib/api/insight-types";
import { HISTOGRAM, histogramLayout, type THistogramColumn } from "#/lib/charts/histogram";
import { integer, score } from "#/lib/format/number";
import { fill } from "#/messages/locale";
import { OVERVIEW_MESSAGE } from "#/messages/overview/message";
import overview from "./overview.module.css";

type THistogramProps = { bins: readonly THistogramBin[]; spread: TSpread; passScore: number };

const describe = (bin: THistogramBin): string =>
	fill(OVERVIEW_MESSAGE.HISTOGRAM_TOOLTIP, { count: bin.calls, from: bin.from, to: bin.to });

export const ScoreHistogram: FC<THistogramProps> = (props): ReactElement => {
	const [tooltip, setTooltip] = useState<TTooltip | null>(null);
	const [asTable, setAsTable] = useState(false);
	const layout = histogramLayout(props.bins, props.passScore);
	const rows = A.map(props.bins, (bin: THistogramBin) => ({
		key: String(bin.from),
		label: fill(OVERVIEW_MESSAGE.HISTOGRAM_BAND, { from: bin.from, to: bin.to }),
		value: integer(bin.calls),
	}));
	const show = (column: THistogramColumn): void =>
		setTooltip({
			left: column.tipLeft,
			top: column.tipTop,
			value: integer(column.bin.calls),
			label: describe(column.bin),
		});
	return (
		<Panel
			title={OVERVIEW_MESSAGE.HISTOGRAM_TITLE}
			caption={OVERVIEW_MESSAGE.HISTOGRAM_CAPTION}
			actions={<TableToggle showing={asTable} onToggle={(): void => setAsTable(!asTable)} />}
		>
			{asTable ? (
				<ChartTable
					caption={OVERVIEW_MESSAGE.HISTOGRAM_TITLE}
					labelHeading={OVERVIEW_MESSAGE.BAND_COLUMN}
					valueHeading={OVERVIEW_MESSAGE.CALLS_COLUMN}
					rows={rows}
				/>
			) : (
				<figure className={styles.figure}>
					<svg
						className={styles.svg}
						viewBox={`0 0 ${HISTOGRAM.WIDTH} ${HISTOGRAM.HEIGHT}`}
						role="img"
						aria-label={OVERVIEW_MESSAGE.HISTOGRAM_TITLE}
					>
						{A.map(layout.ticks, (tick) => (
							<g key={tick.value}>
								<line
									className={styles.grid}
									x1={HISTOGRAM.LEFT}
									x2={HISTOGRAM.WIDTH}
									y1={tick.y}
									y2={tick.y}
								/>
								<text
									className={styles.axis}
									x={HISTOGRAM.LEFT - 6}
									y={tick.y + 4}
									textAnchor="end"
								>
									{integer(tick.value)}
								</text>
							</g>
						))}
						{A.map(layout.columns, (column: THistogramColumn) => (
							<g key={column.bin.from}>
								{column.path ? <path className={styles.mark} d={column.path} /> : null}
								<text
									className={styles.axis}
									x={column.labelX}
									y={column.labelY}
									textAnchor="middle"
								>
									{column.bin.from}
								</text>
							</g>
						))}
						<line
							className={styles.reference}
							x1={layout.passX}
							x2={layout.passX}
							y1={layout.plotTop - 6}
							y2={layout.plotBottom}
						/>
						<text
							className={styles.referenceLabel}
							x={layout.passX - 6}
							y={layout.plotTop + 4}
							textAnchor="end"
						>
							{`${OVERVIEW_MESSAGE.PASS_MARK} ${props.passScore}`}
						</text>
					</svg>
					{A.map(layout.columns, (column: THistogramColumn) => (
						<button
							key={column.bin.from}
							type="button"
							className={styles.hitButton}
							style={column.hit}
							aria-label={describe(column.bin)}
							onPointerEnter={(): void => show(column)}
							onFocus={(): void => show(column)}
							onPointerLeave={(): void => setTooltip(null)}
							onBlur={(): void => setTooltip(null)}
						/>
					))}
					<ChartTooltip tooltip={tooltip} />
				</figure>
			)}
			<dl className={overview.spread}>
				<div>
					<dt>{OVERVIEW_MESSAGE.MEDIAN}</dt>
					<dd>{score(props.spread.median)}</dd>
				</div>
				<div>
					<dt>{OVERVIEW_MESSAGE.LOWEST}</dt>
					<dd>{score(props.spread.lowest)}</dd>
				</div>
				<div>
					<dt>{OVERVIEW_MESSAGE.BELOW_PASS}</dt>
					<dd>{integer(props.spread.below_pass)}</dd>
				</div>
			</dl>
		</Panel>
	);
};
