import { G } from "@mobily/ts-belt";
import { match } from "ts-pattern";
import type { TAuditEntry } from "#/lib/api/types";
import { score } from "#/lib/format/number";
import { clock } from "#/lib/format/time";
import { CALL_MESSAGE } from "#/messages/call/message";
import { fill } from "#/messages/locale";
import { REASON_MESSAGE } from "#/messages/reason/message";
import { STATUS_MESSAGE } from "#/messages/status/message";
import { AUDIT_ACTION, SYSTEM_ACTOR, type TAuditAction, type TItemStatus } from "#/shared/domain";

export type TAuditView = {
	id: number;
	action: TAuditAction;
	title: string;
	actor: string;
	detail: string;
	at: string;
};

const text = (value: unknown): string => (G.isString(value) ? value : "");
const number = (value: unknown): number | null => (G.isNumber(value) ? value : null);
const status = (value: unknown): string =>
	(STATUS_MESSAGE.ITEM as Record<string, string>)[text(value) as TItemStatus] ?? text(value);

const describe = (entry: TAuditEntry): string =>
	match(entry.action as TAuditAction)
		.with(AUDIT_ACTION.CALL_SCORED, (): string =>
			fill(CALL_MESSAGE.AUDIT_SCORED, {
				score: score(number(entry.detail.score)),
				rubric: text(entry.detail.rubric),
			}),
		)
		.with(AUDIT_ACTION.ITEM_OVERRIDDEN, (): string =>
			fill(CALL_MESSAGE.AUDIT_OVERRIDE, {
				item: text(entry.detail.item),
				from: status(entry.detail.from),
				to: status(entry.detail.to),
				reason: text(entry.detail.reason),
			}),
		)
		.with(AUDIT_ACTION.AUDIO_PLAYED, (): string =>
			fill(CALL_MESSAGE.AUDIT_PLAYED, { time: clock(number(entry.detail.from_s) ?? 0) }),
		)
		.otherwise((): string => "");

export const auditView = (entry: TAuditEntry): TAuditView => ({
	id: entry.id,
	action: entry.action as TAuditAction,
	title: (REASON_MESSAGE.AUDIT as Record<string, string>)[entry.action] ?? entry.action,
	actor: entry.actor === SYSTEM_ACTOR ? CALL_MESSAGE.AUDIT_SYSTEM : entry.actor,
	detail: describe(entry),
	at: entry.created_at,
});
