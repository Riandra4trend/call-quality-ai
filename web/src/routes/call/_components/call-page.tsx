import { Link } from "@tanstack/react-router";
import { ChevronLeft } from "lucide-react";
import type { FC, ReactElement } from "react";
import { Panel } from "#/components/panel";
import { ErrorState, LoadingState } from "#/components/states";
import { CALL_MESSAGE } from "#/messages/call/message";
import { ROUTE } from "#/shared/app";
import { useCall, useCallId } from "../_hooks/use-call";
import styles from "./call.module.css";
import { CallWorkspace } from "./call-workspace";

export const CallPage: FC = (): ReactElement => {
	const id = useCallId();
	const call = useCall(id);
	return (
		<>
			<Link to={ROUTE.CALLS} className={styles.back}>
				<ChevronLeft size={16} aria-hidden="true" />
				{CALL_MESSAGE.BACK}
			</Link>
			{call.isError ? (
				<Panel>
					<ErrorState error={call.error} onRetry={(): void => void call.refetch()} />
				</Panel>
			) : null}
			{call.isPending ? (
				<Panel>
					<LoadingState rows={12} />
				</Panel>
			) : null}
			{call.data ? <CallWorkspace key={call.data.id} call={call.data} /> : null}
		</>
	);
};
