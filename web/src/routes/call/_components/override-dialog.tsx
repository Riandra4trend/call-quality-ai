import { A, D } from "@mobily/ts-belt";
import type { ChangeEvent, FC, ReactElement } from "react";
import { BUTTON_KIND, Button } from "#/components/button";
import { errorText } from "#/components/states";
import type { TItemResult } from "#/lib/api/types";
import { CALL_MESSAGE } from "#/messages/call/message";
import { COMMON_MESSAGE } from "#/messages/common/message";
import { fill } from "#/messages/locale";
import { STATUS_MESSAGE } from "#/messages/status/message";
import {
	DECISION,
	OVERRIDE_REASON_MAX,
	OVERRIDE_REASON_MIN,
	type TDecision,
} from "#/shared/domain";
import { useOverrideForm } from "../_hooks/use-override-form";
import styles from "./override-dialog.module.css";

type TOverrideDialogProps = { callId: string; item: TItemResult | null; onClose: () => void };

const REASON_ID = "override-reason";
const DECISION_NAME = "override-decision";

export const OverrideDialog: FC<TOverrideDialogProps> = (props): ReactElement => {
	const form = useOverrideForm(props.callId, props.item, props.onClose);
	return (
		<dialog
			ref={form.dialog}
			className={styles.dialog}
			onClose={props.onClose}
			aria-labelledby="override-title"
		>
			<form className={styles.form} onSubmit={form.submit}>
				<h2 id="override-title" className={styles.title}>
					{fill(CALL_MESSAGE.DIALOG_TITLE, { item: props.item?.title ?? "" })}
				</h2>
				<p className={styles.engine}>
					{fill(CALL_MESSAGE.DIALOG_ENGINE, {
						status: props.item
							? STATUS_MESSAGE.ITEM[props.item.auto_status]
							: COMMON_MESSAGE.NOT_SET,
					})}
				</p>
				<fieldset className={styles.fieldset}>
					<legend className={styles.legend}>{CALL_MESSAGE.DIALOG_DECISION}</legend>
					<div className={styles.choices}>
						{A.map(D.values(DECISION), (decision: TDecision) => (
							<label key={decision} className={styles.choice}>
								<input
									type="radio"
									name={DECISION_NAME}
									value={decision}
									checked={form.decision === decision}
									onChange={(): void => form.setDecision(decision)}
								/>
								{STATUS_MESSAGE.ITEM[decision]}
							</label>
						))}
					</div>
				</fieldset>
				<div>
					<label className={styles.label} htmlFor={REASON_ID}>
						{CALL_MESSAGE.DIALOG_REASON}
					</label>
					<textarea
						id={REASON_ID}
						className={styles.textarea}
						value={form.reason}
						maxLength={OVERRIDE_REASON_MAX}
						required
						onChange={(event: ChangeEvent<HTMLTextAreaElement>): void =>
							form.setReason(event.target.value)
						}
					/>
					<p className={styles.help}>
						{fill(CALL_MESSAGE.DIALOG_REASON_HINT, { min: OVERRIDE_REASON_MIN })}
					</p>
				</div>
				{form.error ? (
					<p className={styles.error} role="alert">
						{errorText(form.error)}
					</p>
				) : null}
				<div className={styles.actions}>
					<Button onClick={props.onClose}>{COMMON_MESSAGE.CANCEL}</Button>
					<Button type="submit" kind={BUTTON_KIND.PRIMARY} disabled={!form.valid || form.saving}>
						{form.saving ? CALL_MESSAGE.DIALOG_SAVING : CALL_MESSAGE.DIALOG_SAVE}
					</Button>
				</div>
			</form>
		</dialog>
	);
};
