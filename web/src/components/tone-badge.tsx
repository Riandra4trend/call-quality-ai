import type { LucideIcon } from "lucide-react";
import type { FC, ReactElement } from "react";
import type { TTone } from "#/lib/status";
import styles from "./badge.module.css";

type TToneBadgeProps = { tone: TTone; icon: LucideIcon; label: string; title?: string };

const ICON_SIZE = 13;

export const ToneBadge: FC<TToneBadgeProps> = (props): ReactElement => {
	const Icon = props.icon;
	return (
		<span className={`${styles.badge} ${styles[props.tone]}`} title={props.title}>
			<Icon size={ICON_SIZE} strokeWidth={2.4} aria-hidden="true" />
			{props.label}
		</span>
	);
};
