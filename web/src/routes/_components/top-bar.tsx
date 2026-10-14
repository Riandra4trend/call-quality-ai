import { A } from "@mobily/ts-belt";
import { FlaskConical, Menu, UserCheck } from "lucide-react";
import type { ChangeEvent, FC, ReactElement } from "react";
import { Button } from "#/components/button";
import { APP_MESSAGE } from "#/messages/app/message";
import { ACTIVE_LOCALE, LOCALE, saveLocale, type TLocale } from "#/messages/locale";
import { REVIEWERS } from "#/shared/domain";
import { useReviewer } from "../_hooks/use-reviewer";
import styles from "./top-bar.module.css";

type TTopBarProps = { onMenu: () => void };

const LANGUAGES: readonly { value: TLocale; label: string }[] = [
	{ value: LOCALE.EN, label: APP_MESSAGE.LANGUAGE_EN },
	{ value: LOCALE.ID, label: APP_MESSAGE.LANGUAGE_ID },
];

const switchLanguage = (event: ChangeEvent<HTMLSelectElement>): void => {
	saveLocale(event.target.value as TLocale);
	window.location.reload();
};

export const TopBar: FC<TTopBarProps> = (props): ReactElement => {
	const [reviewer, setReviewer] = useReviewer();
	return (
		<header className={styles.bar}>
			<Button
				className={styles.menu}
				iconOnly
				aria-label={APP_MESSAGE.MENU_OPEN}
				onClick={props.onMenu}
			>
				<Menu size={18} aria-hidden="true" />
			</Button>
			<div className={styles.tenant}>
				<span className={styles.tenantName}>{APP_MESSAGE.TENANT}</span>
				<span className={styles.synthetic} title={APP_MESSAGE.SYNTHETIC_HINT}>
					<FlaskConical size={13} aria-hidden="true" />
					{APP_MESSAGE.SYNTHETIC}
				</span>
			</div>
			<span className={styles.spacer} />
			<div className={styles.controls}>
				<label className={styles.inline}>
					<UserCheck size={15} aria-hidden="true" />
					<span className={styles.inlineLabel}>{APP_MESSAGE.REVIEWER_LABEL}</span>
					<select
						className={styles.select}
						value={reviewer}
						aria-label={APP_MESSAGE.REVIEWER_LABEL}
						onChange={(event: ChangeEvent<HTMLSelectElement>): void =>
							setReviewer(event.target.value)
						}
					>
						{A.map(REVIEWERS, (name: string) => (
							<option key={name} value={name}>
								{name}
							</option>
						))}
					</select>
				</label>
				<label className={styles.inline}>
					<span className={styles.inlineLabel}>{APP_MESSAGE.LANGUAGE_LABEL}</span>
					<select
						className={styles.select}
						value={ACTIVE_LOCALE}
						aria-label={APP_MESSAGE.LANGUAGE_LABEL}
						onChange={switchLanguage}
					>
						{A.map(LANGUAGES, (language) => (
							<option key={language.value} value={language.value}>
								{language.label}
							</option>
						))}
					</select>
				</label>
			</div>
		</header>
	);
};
