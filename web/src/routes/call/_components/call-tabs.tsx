import { A } from "@mobily/ts-belt";
import type { FC, ReactElement, ReactNode } from "react";
import { CALL_MESSAGE } from "#/messages/call/message";
import { TAB, type TTab } from "../_hooks/use-call-view";
import styles from "./call.module.css";

type TCallTabsProps = {
	tabs: readonly TTab[];
	active: TTab;
	onSelect: (tab: TTab) => void;
	panels: Partial<Record<TTab, ReactNode>>;
	idPrefix: string;
};

const LABEL: Record<TTab, string> = {
	[TAB.TRANSCRIPT]: CALL_MESSAGE.TAB_TRANSCRIPT,
	[TAB.SCORECARD]: CALL_MESSAGE.TAB_SCORECARD,
	[TAB.CONVERSATION]: CALL_MESSAGE.TAB_CONVERSATION,
	[TAB.AUDIT]: CALL_MESSAGE.TAB_AUDIT,
};

export const CallTabs: FC<TCallTabsProps> = (props): ReactElement => {
	const active = A.includes(props.tabs, props.active) ? props.active : props.tabs[0];
	return (
		<>
			<div className={styles.tabs} role="tablist">
				{A.map(props.tabs, (tab: TTab) => (
					<button
						key={tab}
						type="button"
						role="tab"
						id={`${props.idPrefix}-${tab}`}
						aria-selected={tab === active}
						aria-controls={`${props.idPrefix}-${tab}-panel`}
						className={styles.tab}
						onClick={(): void => props.onSelect(tab)}
					>
						{LABEL[tab]}
					</button>
				))}
			</div>
			<div
				className={styles.tabPanel}
				role="tabpanel"
				id={`${props.idPrefix}-${active}-panel`}
				aria-labelledby={`${props.idPrefix}-${active}`}
			>
				{props.panels[active]}
			</div>
		</>
	);
};
