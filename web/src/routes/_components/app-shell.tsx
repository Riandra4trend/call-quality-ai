import { Link, Outlet } from "@tanstack/react-router";
import { Compass } from "lucide-react";
import { type FC, type ReactElement, useState } from "react";
import { EmptyState } from "#/components/states";
import { APP_MESSAGE } from "#/messages/app/message";
import { ROUTE } from "#/shared/app";
import styles from "./app-shell.module.css";
import { Nav } from "./nav";
import { TopBar } from "./top-bar";

const CONTENT_ID = "content";

export const AppShell: FC = (): ReactElement => {
	const [open, setOpen] = useState(false);
	return (
		<div className={styles.shell}>
			<a className={styles.skip} href={`#${CONTENT_ID}`}>
				{APP_MESSAGE.SKIP}
			</a>
			<Nav open={open} onNavigate={(): void => setOpen(false)} />
			{open ? (
				<button
					type="button"
					className={styles.backdrop}
					aria-label={APP_MESSAGE.MENU_CLOSE}
					onClick={(): void => setOpen(false)}
				/>
			) : null}
			<div className={styles.main}>
				<TopBar onMenu={(): void => setOpen(true)} />
				<main id={CONTENT_ID} className={styles.content}>
					<Outlet />
				</main>
			</div>
		</div>
	);
};

export const NotFound: FC = (): ReactElement => (
	<EmptyState
		icon={Compass}
		title={APP_MESSAGE.NOT_FOUND_TITLE}
		body={APP_MESSAGE.NOT_FOUND_BODY}
		action={<Link to={ROUTE.OVERVIEW}>{APP_MESSAGE.BACK_HOME}</Link>}
	/>
);
