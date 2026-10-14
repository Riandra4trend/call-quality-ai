import type { LucideIcon } from "lucide-react";
import type { FC, ReactElement, ReactNode } from "react";
import { match } from "ts-pattern";
import { TONE, type TTone } from "#/lib/status";
import styles from "./panel.module.css";

type TPanelProps = {
	title?: string;
	caption?: string;
	actions?: ReactNode;
	flush?: boolean;
	className?: string;
	labelledBy?: string;
	children: ReactNode;
};

export const Panel: FC<TPanelProps> = (props): ReactElement => (
	<section className={`${styles.panel} ${props.className ?? ""}`} aria-label={props.title}>
		{props.title ? (
			<header className={styles.header}>
				<div>
					<h2 className={styles.title}>{props.title}</h2>
					{props.caption ? <p className={styles.caption}>{props.caption}</p> : null}
				</div>
				{props.actions ? <div className={styles.actions}>{props.actions}</div> : null}
			</header>
		) : null}
		<div className={props.flush ? styles.flush : styles.body}>{props.children}</div>
	</section>
);

type TPageHeaderProps = { title: string; subtitle?: string; children?: ReactNode };

export const PageHeader: FC<TPageHeaderProps> = (props): ReactElement => (
	<div className={styles.pageHeader}>
		<div>
			<h1 className={styles.pageTitle}>{props.title}</h1>
			{props.subtitle ? <p className={styles.pageSubtitle}>{props.subtitle}</p> : null}
		</div>
		{props.children}
	</div>
);

type TKpiTileProps = { label: string; value: string; hint: string; icon: LucideIcon; tone?: TTone };

const iconClass = (tone: TTone | undefined): string =>
	match(tone)
		.with(TONE.FLAG, (): string => styles.flagIcon)
		.with(TONE.ATTENTION, (): string => styles.attentionIcon)
		.with(TONE.PASS, (): string => styles.passIcon)
		.otherwise((): string => "");

export const KpiTile: FC<TKpiTileProps> = (props): ReactElement => {
	const Icon = props.icon;
	return (
		<div className={`${styles.panel} ${styles.kpi}`}>
			<span className={`${styles.kpiLabel} ${iconClass(props.tone)}`}>
				<Icon size={16} aria-hidden="true" />
				{props.label}
			</span>
			<span className={styles.kpiValue}>{props.value}</span>
			<span className={styles.kpiHint}>{props.hint}</span>
		</div>
	);
};
