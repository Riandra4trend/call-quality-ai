import { A } from "@mobily/ts-belt";
import { type FC, type ReactElement, useState } from "react";
import chart from "#/components/chart.module.css";
import { ChartTable, ChartTooltip, TableToggle, type TTooltip } from "#/components/chart-parts";
import type { TSentiment } from "#/lib/api/types";
import {
	SENTIMENT,
	SENTIMENT_HIT_PX,
	sentimentLayout,
	type TSentimentDot,
} from "#/lib/charts/sentiment";
import { signed } from "#/lib/format/number";
import { clock } from "#/lib/format/time";
import { CALL_MESSAGE } from "#/messages/call/message";
import { fill } from "#/messages/locale";
import styles from "./conversation.module.css";

type TSentimentChartProps = { sentiment: TSentiment; duration: number };

const tipFor = (dot: TSentimentDot): TTooltip => ({
	left: dot.left,
	top: dot.top,
	value: signed(dot.point.score),
	label: clock(dot.point.time_s),
});

export const SentimentChart: FC<TSentimentChartProps> = (props): ReactElement => {
	const [tooltip, setTooltip] = useState<TTooltip | null>(null);
	const [asTable, setAsTable] = useState(false);
	const layout = sentimentLayout(props.sentiment.points, props.duration);
	const describe = (dot: TSentimentDot): string =>
		fill(CALL_MESSAGE.SENTIMENT_POINT, {
			time: clock(dot.point.time_s),
			score: signed(dot.point.score),
		});
	const rows = A.map(layout.dots, (dot: TSentimentDot) => ({
		key: dot.point.line_id,
		label: clock(dot.point.time_s),
		value: signed(dot.point.score),
	}));
	return (
		<div>
			<div className={styles.chartHead}>
				<div>
					<h3 className={styles.subTitle}>{CALL_MESSAGE.SENTIMENT_TITLE}</h3>
					<p className={styles.caption}>{CALL_MESSAGE.SENTIMENT_CAPTION}</p>
				</div>
				<TableToggle showing={asTable} onToggle={(): void => setAsTable(!asTable)} />
			</div>
			{asTable ? (
				<ChartTable
					caption={CALL_MESSAGE.SENTIMENT_TITLE}
					labelHeading={CALL_MESSAGE.TIME_COLUMN}
					valueHeading={CALL_MESSAGE.SCORE_COLUMN}
					rows={rows}
				/>
			) : (
				<figure className={chart.figure}>
					<svg
						className={chart.svg}
						viewBox={`0 0 ${SENTIMENT.WIDTH} ${SENTIMENT.HEIGHT}`}
						role="img"
						aria-label={CALL_MESSAGE.SENTIMENT_TITLE}
					>
						{A.map(layout.ticks, (tick) => (
							<g key={tick.value}>
								<line
									className={chart.grid}
									x1={SENTIMENT.LEFT}
									x2={SENTIMENT.WIDTH - SENTIMENT.RIGHT}
									y1={tick.y}
									y2={tick.y}
								/>
								<text className={chart.axis} x={SENTIMENT.LEFT - 6} y={tick.y + 4} textAnchor="end">
									{tick.value}
								</text>
							</g>
						))}
						<line
							className={chart.reference}
							x1={SENTIMENT.LEFT}
							x2={SENTIMENT.WIDTH - SENTIMENT.RIGHT}
							y1={layout.zeroY}
							y2={layout.zeroY}
						/>
						<text
							className={chart.referenceLabel}
							x={SENTIMENT.WIDTH - SENTIMENT.RIGHT}
							y={layout.zeroY - 5}
							textAnchor="end"
						>
							{CALL_MESSAGE.NEUTRAL}
						</text>
						{A.map(layout.timeTicks, (tick) => (
							<text
								key={tick.value}
								className={chart.axis}
								x={tick.x}
								y={SENTIMENT.HEIGHT - 6}
								textAnchor="middle"
							>
								{clock(tick.value)}
							</text>
						))}
						<path className={styles.line} d={layout.path} />
						{A.map(layout.dots, (dot: TSentimentDot) => (
							<g key={dot.point.line_id}>
								<circle className={styles.dot} cx={dot.x} cy={dot.y} r={SENTIMENT.RADIUS} />
							</g>
						))}
					</svg>
					{A.map(layout.dots, (dot: TSentimentDot) => (
						<button
							key={dot.point.line_id}
							type="button"
							className={chart.hitDot}
							style={{
								left: dot.left,
								top: dot.top,
								width: SENTIMENT_HIT_PX,
								height: SENTIMENT_HIT_PX,
							}}
							aria-label={describe(dot)}
							onPointerEnter={(): void => setTooltip(tipFor(dot))}
							onFocus={(): void => setTooltip(tipFor(dot))}
							onPointerLeave={(): void => setTooltip(null)}
							onBlur={(): void => setTooltip(null)}
						/>
					))}
					<ChartTooltip tooltip={tooltip} />
				</figure>
			)}
		</div>
	);
};
