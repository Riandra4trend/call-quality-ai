import { A } from "@mobily/ts-belt";
import { ShieldAlert } from "lucide-react";
import { type FC, type ReactElement, useState } from "react";
import { ChartTable, TableToggle } from "#/components/chart-parts";
import { Panel } from "#/components/panel";
import type { TItemRate } from "#/lib/api/insight-types";
import { percent } from "#/lib/format/number";
import { fill } from "#/messages/locale";
import { OVERVIEW_MESSAGE } from "#/messages/overview/message";
import { STATUS_MESSAGE } from "#/messages/status/message";
import styles from "./overview.module.css";

type TFailRateProps = { items: readonly TItemRate[] };

const BAR_SHARE = 100;

export const FailRateBars: FC<TFailRateProps> = (props): ReactElement => {
	const [asTable, setAsTable] = useState(false);
	const top = A.reduce(props.items, 0, (max: number, item: TItemRate) =>
		Math.max(max, item.fail_rate ?? 0),
	);
	const rows = A.map(props.items, (item: TItemRate) => ({
		key: item.item_id,
		label: item.title,
		value: percent(item.fail_rate),
	}));
	return (
		<Panel
			title={OVERVIEW_MESSAGE.ITEMS_TITLE}
			caption={OVERVIEW_MESSAGE.ITEMS_CAPTION}
			actions={<TableToggle showing={asTable} onToggle={(): void => setAsTable(!asTable)} />}
		>
			{asTable ? (
				<ChartTable
					caption={OVERVIEW_MESSAGE.ITEMS_TITLE}
					labelHeading={OVERVIEW_MESSAGE.ITEM_COLUMN}
					valueHeading={OVERVIEW_MESSAGE.FAIL_RATE_COLUMN}
					rows={rows}
				/>
			) : (
				<ul className={styles.bars}>
					{A.map(props.items, (item: TItemRate) => {
						const share = top > 0 ? ((item.fail_rate ?? 0) / top) * BAR_SHARE : 0;
						const detail = fill(OVERVIEW_MESSAGE.ITEMS_TOOLTIP, {
							failed: item.failed,
							decided: item.decided,
						});
						return (
							<li key={item.item_id} className={styles.barRow} title={detail}>
								<span className={styles.barLabel}>
									{item.critical ? (
										<ShieldAlert
											size={13}
											className={styles.critical}
											aria-label={STATUS_MESSAGE.CRITICAL}
										/>
									) : null}
									{item.title}
								</span>
								<span className={styles.barTrack}>
									<span className={styles.barFill} style={{ width: `${share}%` }} />
								</span>
								<span className={`${styles.barValue} tabular`}>{percent(item.fail_rate)}</span>
							</li>
						);
					})}
				</ul>
			)}
		</Panel>
	);
};
