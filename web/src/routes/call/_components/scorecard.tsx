import { A } from "@mobily/ts-belt";
import { Pencil, ShieldAlert } from "lucide-react";
import type { FC, ReactElement } from "react";
import { match } from "ts-pattern";
import { BUTTON_KIND, Button } from "#/components/button";
import { ItemStatusBadge } from "#/components/status-badges";
import type { TEvidence, TItemResult, TLine } from "#/lib/api/types";
import { CALL_MESSAGE } from "#/messages/call/message";
import { fill } from "#/messages/locale";
import { REASON_MESSAGE } from "#/messages/reason/message";
import { STATUS_MESSAGE } from "#/messages/status/message";
import { ITEM_STATUS } from "#/shared/domain";
import type { TProblem } from "#/shared/reasons";
import { groupItems, measures, type TItemGroup, type TMeasureView } from "../_hooks/scorecard-view";
import { EvidenceList } from "./evidence-list";
import styles from "./scorecard.module.css";

type TScorecardProps = {
	items: readonly TItemResult[];
	lines: Record<string, TLine>;
	locked: boolean;
	onPlay: (evidence: TEvidence) => void;
	onOverride: (item: TItemResult) => void;
};

type TItemCardProps = Omit<TScorecardProps, "items"> & { item: TItemResult };

const itemClass = (item: TItemResult): string =>
	match(item.status)
		.with(ITEM_STATUS.FAIL, (): string => styles.failed)
		.with(ITEM_STATUS.NEEDS_REVIEW, (): string => styles.pending)
		.otherwise((): string => "");

const ItemCard: FC<TItemCardProps> = (props): ReactElement => {
	const item = props.item;
	return (
		<li className={`${styles.item} ${itemClass(item)}`}>
			<div className={styles.summary}>
				<ItemStatusBadge status={item.status} />
				<div>
					<p className={styles.title}>
						{item.title}
						{item.critical ? (
							<ShieldAlert
								size={14}
								className={styles.critical}
								aria-label={CALL_MESSAGE.CRITICAL}
							/>
						) : null}
					</p>
					<p className={styles.reason}>{REASON_MESSAGE.REASON[item.reason]}</p>
				</div>
				<div className={styles.side}>
					<span className={styles.weight}>
						{fill(CALL_MESSAGE.WEIGHT, { weight: item.weight })}
					</span>
					<Button
						kind={BUTTON_KIND.GHOST}
						small
						disabled={props.locked}
						onClick={(): void => props.onOverride(item)}
					>
						<Pencil size={13} aria-hidden="true" />
						{CALL_MESSAGE.OVERRIDE}
					</Button>
				</div>
				{item.override ? (
					<p className={styles.override}>
						{fill(CALL_MESSAGE.OVERRIDDEN, {
							reviewer: item.override.reviewer,
							reason: item.override.reason,
						})}{" "}
						{fill(CALL_MESSAGE.ENGINE_SAID, { status: STATUS_MESSAGE.ITEM[item.auto_status] })}
					</p>
				) : null}
				{A.isEmpty(item.problems) ? null : (
					<ul className={styles.problems}>
						{A.map(item.problems, (problem: TProblem) => (
							<li key={problem}>{REASON_MESSAGE.PROBLEM[problem]}</li>
						))}
					</ul>
				)}
				{A.isEmpty(measures(item)) ? null : (
					<p className={styles.measured}>
						{A.map(measures(item), (measure: TMeasureView) => (
							<span key={measure.key}>
								{fill(CALL_MESSAGE.MEASURE_VALUE, { label: measure.label, value: measure.value })}
							</span>
						))}
					</p>
				)}
			</div>
			{A.isEmpty(item.evidence) ? null : (
				<EvidenceList evidence={item.evidence} lines={props.lines} onPlay={props.onPlay} />
			)}
		</li>
	);
};

export const Scorecard: FC<TScorecardProps> = (props): ReactElement => (
	<>
		<p className={styles.hint}>{CALL_MESSAGE.SCORECARD_HINT}</p>
		{A.map(groupItems(props.items), (group: TItemGroup) => (
			<section
				key={group.category}
				className={styles.group}
				aria-label={STATUS_MESSAGE.CATEGORY[group.category]}
			>
				<h3 className={styles.groupTitle}>{STATUS_MESSAGE.CATEGORY[group.category]}</h3>
				<ul className={styles.items}>
					{A.map(group.items, (item: TItemResult) => (
						<ItemCard
							key={item.item_id}
							item={item}
							lines={props.lines}
							locked={props.locked}
							onPlay={props.onPlay}
							onOverride={props.onOverride}
						/>
					))}
				</ul>
			</section>
		))}
	</>
);
