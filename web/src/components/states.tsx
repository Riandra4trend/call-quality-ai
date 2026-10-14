import { A } from "@mobily/ts-belt";
import { CircleAlert, Inbox, type LucideIcon, WifiOff } from "lucide-react";
import type { FC, ReactElement, ReactNode } from "react";
import { asApiError } from "#/lib/api/errors";
import { COMMON_MESSAGE } from "#/messages/common/message";
import { ERROR_MESSAGE } from "#/messages/error/message";
import { fill } from "#/messages/locale";
import { API_ERROR_CODE } from "#/shared/api";
import { Button } from "./button";
import styles from "./states.module.css";

type TLoadingProps = { rows?: number };

const DEFAULT_ROWS = 6;

export const LoadingState: FC<TLoadingProps> = (props): ReactElement => (
	<div className={styles.skeleton} role="status" aria-live="polite">
		<span className="sr-only">{COMMON_MESSAGE.LOADING}</span>
		{A.makeWithIndex(props.rows ?? DEFAULT_ROWS, (index: number) => (
			<span key={index} className={styles.bar} />
		))}
	</div>
);

type TEmptyProps = { title: string; body: string; icon?: LucideIcon; action?: ReactNode };

export const EmptyState: FC<TEmptyProps> = (props): ReactElement => {
	const Icon = props.icon ?? Inbox;
	return (
		<div className={styles.state}>
			<span className={styles.icon}>
				<Icon size={20} aria-hidden="true" />
			</span>
			<p className={styles.title}>{props.title}</p>
			<p className={styles.body}>{props.body}</p>
			{props.action}
		</div>
	);
};

type TErrorProps = { error: unknown; onRetry?: () => void };

const messageFor = (code: string): string =>
	(ERROR_MESSAGE.CODE as Record<string, string>)[code] ??
	ERROR_MESSAGE.CODE[API_ERROR_CODE.UNKNOWN];

export const ErrorState: FC<TErrorProps> = (props): ReactElement => {
	const error = asApiError(props.error);
	const Icon = error.code === API_ERROR_CODE.NETWORK ? WifiOff : CircleAlert;
	return (
		<div className={styles.state} role="alert">
			<span className={`${styles.icon} ${styles.errorIcon}`}>
				<Icon size={20} aria-hidden="true" />
			</span>
			<p className={styles.title}>{COMMON_MESSAGE.ERROR_TITLE}</p>
			<p className={styles.body}>{messageFor(error.code)}</p>
			{error.requestId ? (
				<p className={styles.reference}>
					{fill(COMMON_MESSAGE.REFERENCE, { id: error.requestId })}
				</p>
			) : null}
			{props.onRetry ? <Button onClick={props.onRetry}>{COMMON_MESSAGE.RETRY}</Button> : null}
		</div>
	);
};

export const errorText = (error: unknown): string => messageFor(asApiError(error).code);
