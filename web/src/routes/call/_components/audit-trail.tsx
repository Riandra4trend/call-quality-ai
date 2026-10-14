import { A } from "@mobily/ts-belt";
import { Cpu, Headphones, History, type LucideIcon, Pencil, UserCheck } from "lucide-react";
import type { FC, ReactElement } from "react";
import { match } from "ts-pattern";
import { EmptyState, ErrorState, LoadingState } from "#/components/states";
import type { TAuditEntry } from "#/lib/api/types";
import { dateTime } from "#/lib/format/time";
import { CALL_MESSAGE } from "#/messages/call/message";
import { COMMON_MESSAGE } from "#/messages/common/message";
import { fill } from "#/messages/locale";
import { AUDIT_ACTION, type TAuditAction } from "#/shared/domain";
import { auditView, type TAuditView } from "../_hooks/audit-view";
import styles from "./conversation.module.css";

type TAuditTrailProps = {
	entries: readonly TAuditEntry[] | undefined;
	error: unknown;
	loading: boolean;
};

const iconFor = (action: TAuditAction): LucideIcon =>
	match(action)
		.with(AUDIT_ACTION.CALL_SCORED, (): LucideIcon => Cpu)
		.with(AUDIT_ACTION.ITEM_OVERRIDDEN, (): LucideIcon => Pencil)
		.with(AUDIT_ACTION.REVIEW_COMPLETED, AUDIT_ACTION.REVIEW_REOPENED, (): LucideIcon => UserCheck)
		.with(AUDIT_ACTION.AUDIO_PLAYED, (): LucideIcon => Headphones)
		.exhaustive();

const AUDIT_STATE = { ERROR: "error", LOADING: "loading", EMPTY: "empty", READY: "ready" } as const;
type TAuditState = (typeof AUDIT_STATE)[keyof typeof AUDIT_STATE];

const stateOf = (props: TAuditTrailProps): TAuditState =>
	match(props)
		.when(
			(value: TAuditTrailProps): boolean => Boolean(value.error),
			(): TAuditState => AUDIT_STATE.ERROR,
		)
		.when(
			(value: TAuditTrailProps): boolean => value.loading || value.entries === undefined,
			(): TAuditState => AUDIT_STATE.LOADING,
		)
		.when(
			(value: TAuditTrailProps): boolean => A.isEmpty(value.entries ?? []),
			(): TAuditState => AUDIT_STATE.EMPTY,
		)
		.otherwise((): TAuditState => AUDIT_STATE.READY);

type TEntriesProps = { entries: readonly TAuditEntry[] };

const Entries: FC<TEntriesProps> = (props): ReactElement => (
	<ol className={styles.audit}>
		{A.map(A.reverse(A.map(props.entries, auditView)), (entry: TAuditView) => {
			const Icon = iconFor(entry.action);
			return (
				<li key={entry.id} className={styles.entry}>
					<span className={styles.entryIcon}>
						<Icon size={14} aria-hidden="true" />
					</span>
					<div>
						<p className={styles.entryTitle}>{entry.title}</p>
						<p className={styles.entryMeta}>
							{fill(COMMON_MESSAGE.PAIR, { first: entry.actor, second: dateTime(entry.at) })}
						</p>
						{entry.detail ? <p className={styles.entryDetail}>{entry.detail}</p> : null}
					</div>
				</li>
			);
		})}
	</ol>
);

export const AuditTrail: FC<TAuditTrailProps> = (props): ReactElement =>
	match(stateOf(props))
		.with(AUDIT_STATE.ERROR, (): ReactElement => <ErrorState error={props.error} />)
		.with(AUDIT_STATE.LOADING, (): ReactElement => <LoadingState rows={4} />)
		.with(
			AUDIT_STATE.EMPTY,
			(): ReactElement => (
				<EmptyState icon={History} title={CALL_MESSAGE.TAB_AUDIT} body={CALL_MESSAGE.AUDIT_EMPTY} />
			),
		)
		.with(AUDIT_STATE.READY, (): ReactElement => <Entries entries={props.entries ?? []} />)
		.exhaustive();
