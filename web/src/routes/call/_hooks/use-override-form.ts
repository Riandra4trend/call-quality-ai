import { type FormEvent, useEffect, useRef, useState } from "react";
import type { TItemResult } from "#/lib/api/types";
import { DECISION, ITEM_STATUS, OVERRIDE_REASON_MIN, type TDecision } from "#/shared/domain";
import { useOverride } from "./use-call";

export type TOverrideForm = {
	dialog: React.RefObject<HTMLDialogElement | null>;
	decision: TDecision;
	setDecision: (decision: TDecision) => void;
	reason: string;
	setReason: (reason: string) => void;
	valid: boolean;
	saving: boolean;
	error: unknown;
	submit: (event: FormEvent<HTMLFormElement>) => void;
};

const suggested = (item: TItemResult | null): TDecision =>
	item?.status === ITEM_STATUS.PASS ? DECISION.FAIL : DECISION.PASS;

export const useOverrideForm = (
	callId: string,
	item: TItemResult | null,
	onDone: () => void,
): TOverrideForm => {
	const dialog = useRef<HTMLDialogElement | null>(null);
	const mutation = useOverride(callId);
	const [decision, setDecision] = useState<TDecision>(suggested(item));
	const [reason, setReason] = useState("");

	useEffect((): void => {
		setDecision(suggested(item));
		setReason("");
		mutation.reset();
		if (item !== null && dialog.current && !dialog.current.open) {
			dialog.current.showModal();
		}
		if (item === null && dialog.current?.open) {
			dialog.current.close();
		}
	}, [item]);

	const valid = reason.trim().length >= OVERRIDE_REASON_MIN;
	return {
		dialog,
		decision,
		setDecision,
		reason,
		setReason,
		valid,
		saving: mutation.isPending,
		error: mutation.error,
		submit: (event: FormEvent<HTMLFormElement>): void => {
			event.preventDefault();
			if (item === null || !valid) {
				return;
			}
			mutation.mutate(
				{ itemId: item.item_id, status: decision, reason: reason.trim() },
				{ onSuccess: onDone },
			);
		},
	};
};
