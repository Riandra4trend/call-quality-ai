import { A } from "@mobily/ts-belt";
import { Link } from "@tanstack/react-router";
import {
	AudioLines,
	ClipboardList,
	LayoutDashboard,
	Lock,
	type LucideIcon,
	PhoneCall,
	Scale,
} from "lucide-react";
import type { FC, ReactElement } from "react";
import { APP_MESSAGE } from "#/messages/app/message";
import { fill } from "#/messages/locale";
import { APP_VERSION, ROUTE } from "#/shared/app";
import styles from "./app-shell.module.css";

type TNavItem = { to: string; label: string; icon: LucideIcon; exact: boolean };

const ITEMS: readonly TNavItem[] = [
	{ to: ROUTE.OVERVIEW, label: APP_MESSAGE.NAV_OVERVIEW, icon: LayoutDashboard, exact: true },
	{ to: ROUTE.CALLS, label: APP_MESSAGE.NAV_CALLS, icon: PhoneCall, exact: false },
	{ to: ROUTE.CALIBRATION, label: APP_MESSAGE.NAV_CALIBRATION, icon: Scale, exact: true },
	{ to: ROUTE.RUBRIC, label: APP_MESSAGE.NAV_RUBRIC, icon: ClipboardList, exact: true },
];

type TNavProps = { open: boolean; onNavigate: () => void };

export const Nav: FC<TNavProps> = (props): ReactElement => (
	<nav
		className={`${styles.nav} ${props.open ? styles.navOpen : ""}`}
		aria-label={APP_MESSAGE.NAV_LABEL}
	>
		<div className={styles.brand}>
			<span className={styles.mark}>
				<AudioLines size={20} aria-hidden="true" />
			</span>
			<span>
				<span className={styles.brandName}>{APP_MESSAGE.STUDIO}</span>
				<br />
				<span className={styles.brandSub}>{APP_MESSAGE.PRODUCT}</span>
			</span>
		</div>
		<div className={styles.links}>
			{A.map(ITEMS, (item: TNavItem) => {
				const Icon = item.icon;
				return (
					<Link
						key={item.to}
						to={item.to}
						className={styles.link}
						activeProps={{ className: `${styles.link} ${styles.active}`, "aria-current": "page" }}
						activeOptions={{ exact: item.exact }}
						onClick={props.onNavigate}
					>
						<Icon size={18} aria-hidden="true" />
						{item.label}
					</Link>
				);
			})}
		</div>
		<div className={styles.navFoot}>
			<span className={styles.privacy}>
				<Lock size={14} aria-hidden="true" />
				{APP_MESSAGE.PRIVACY_NOTE}
			</span>
			<span className={styles.version}>{fill(APP_MESSAGE.VERSION, { version: APP_VERSION })}</span>
		</div>
	</nav>
);
