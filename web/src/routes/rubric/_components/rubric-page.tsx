import { A } from "@mobily/ts-belt";
import type { FC, ReactElement } from "react";
import { PageHeader, Panel } from "#/components/panel";
import { ErrorState, LoadingState } from "#/components/states";
import { CriticalBadge } from "#/components/status-badges";
import type { TRubric, TRubricItem } from "#/lib/api/insight-types";
import { COMMON_MESSAGE } from "#/messages/common/message";
import { fill } from "#/messages/locale";
import { RUBRIC_MESSAGE } from "#/messages/rubric/message";
import { STATUS_MESSAGE } from "#/messages/status/message";
import { useRubric } from "../../_hooks/use-rubric";
import { appliesTo, groupRubric, ruleLines, type TRubricGroup } from "../_hooks/rubric-view";
import styles from "./rubric.module.css";

type TRubricItemProps = { item: TRubricItem; rubric: TRubric };

const RubricItemCard: FC<TRubricItemProps> = (props): ReactElement => {
	const item = props.item;
	return (
		<li className={styles.item}>
			<div className={styles.head}>
				<div>
					<p className={styles.title}>{item.title}</p>
					<p className={styles.type}>{STATUS_MESSAGE.ITEM_TYPE[item.type]}</p>
				</div>
				<span className={styles.badges}>
					{item.critical ? <CriticalBadge /> : null}
					<span className={styles.weight}>{item.weight}</span>
				</span>
			</div>
			<p className={styles.description}>{item.description}</p>
			<ul className={styles.rules}>
				{A.map(ruleLines(item, props.rubric), (rule: string) => (
					<li key={rule}>{rule}</li>
				))}
			</ul>
			{item.phrases ? (
				<div className={styles.phrases}>
					<span className="sr-only">{RUBRIC_MESSAGE.PHRASES}</span>
					{A.map(item.phrases, (phrase: string) => (
						<code key={phrase} className={styles.phrase}>
							{phrase}
						</code>
					))}
				</div>
			) : null}
			<p className={styles.applies}>
				{fill(RUBRIC_MESSAGE.APPLIES_VALUE, { types: appliesTo(item) })}
			</p>
		</li>
	);
};

export const RubricPage: FC = (): ReactElement => {
	const query = useRubric();
	const rubric = query.data;
	return (
		<>
			<PageHeader
				title={RUBRIC_MESSAGE.TITLE}
				subtitle={
					rubric
						? fill(RUBRIC_MESSAGE.SUBTITLE, {
								name: rubric.name,
								version: rubric.version,
								pass: rubric.pass_score,
							})
						: undefined
				}
			/>
			{rubric ? <p className={styles.note}>{RUBRIC_MESSAGE.VERSIONED}</p> : null}
			{query.isError ? (
				<Panel>
					<ErrorState error={query.error} onRetry={(): void => void query.refetch()} />
				</Panel>
			) : null}
			{query.isPending ? (
				<Panel title={COMMON_MESSAGE.LOADING}>
					<LoadingState rows={8} />
				</Panel>
			) : null}
			{rubric ? (
				<div className={styles.groups}>
					{A.map(groupRubric(rubric), (group: TRubricGroup) => (
						<Panel key={group.category} title={STATUS_MESSAGE.CATEGORY[group.category]}>
							<ul className={styles.items}>
								{A.map(group.items, (item: TRubricItem) => (
									<RubricItemCard key={item.id} item={item} rubric={rubric} />
								))}
							</ul>
						</Panel>
					))}
				</div>
			) : null}
		</>
	);
};
