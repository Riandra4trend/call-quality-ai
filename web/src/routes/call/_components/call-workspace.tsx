import type { FC, ReactElement } from "react";
import { Panel } from "#/components/panel";
import { errorText } from "#/components/states";
import type { TCallDetail } from "#/lib/api/types";
import { CALL_MESSAGE } from "#/messages/call/message";
import { audioPath } from "#/shared/api";
import { useNarrow } from "../../_hooks/use-narrow";
import { reviewReasons } from "../_hooks/scorecard-view";
import { TAB, type TTab } from "../_hooks/use-call-view";
import { useWorkspace } from "../_hooks/use-workspace";
import { AuditTrail } from "./audit-trail";
import styles from "./call.module.css";
import { CallHeader } from "./call-header";
import { CallTabs } from "./call-tabs";
import { ConversationPanel } from "./conversation-panel";
import { OverrideDialog } from "./override-dialog";
import { Player } from "./player";
import { ReviewBanner } from "./review-banner";
import { Scorecard } from "./scorecard";
import { Transcript } from "./transcript";

type TWorkspaceProps = { call: TCallDetail };

const SIDE_TABS: readonly TTab[] = [TAB.SCORECARD, TAB.CONVERSATION, TAB.AUDIT];
const ALL_TABS: readonly TTab[] = [TAB.TRANSCRIPT, ...SIDE_TABS];
const SIDE_ID = "call-side";
const MOBILE_ID = "call-mobile";

export const CallWorkspace: FC<TWorkspaceProps> = (props): ReactElement => {
	const call = props.call;
	const space = useWorkspace(call);
	const narrow = useNarrow();
	const transcript = (
		<Transcript
			lines={call.lines}
			activeId={space.activeId}
			focus={space.view.focus}
			onPlayFrom={space.playLine}
		/>
	);
	const panels = {
		[TAB.TRANSCRIPT]: transcript,
		[TAB.SCORECARD]: (
			<Scorecard
				items={call.items}
				lines={space.lines}
				locked={space.locked}
				onPlay={space.playEvidence}
				onOverride={space.view.edit}
			/>
		),
		[TAB.CONVERSATION]: <ConversationPanel call={call} />,
		[TAB.AUDIT]: (
			<AuditTrail
				entries={space.audit.data}
				error={space.audit.error}
				loading={space.audit.isPending}
			/>
		),
	};
	return (
		<>
			<Panel flush>
				<CallHeader
					call={call}
					busy={space.review.isPending}
					onReview={(reopen: boolean): void => space.review.mutate(reopen)}
				/>
			</Panel>
			{space.review.error ? (
				<p className={styles.banner} role="alert">
					{errorText(space.review.error)}
				</p>
			) : null}
			{call.needs_review && reviewReasons(call).length > 0 ? <ReviewBanner call={call} /> : null}
			<div className={styles.stack}>
				<Player source={audioPath(call.id)} player={space.player} view={space.wave} />
				{narrow ? (
					<Panel flush>
						<CallTabs
							tabs={ALL_TABS}
							active={space.view.tab}
							onSelect={space.view.setTab}
							panels={panels}
							idPrefix={MOBILE_ID}
						/>
					</Panel>
				) : (
					<div className={styles.body}>
						<Panel title={CALL_MESSAGE.TAB_TRANSCRIPT} flush>
							{transcript}
						</Panel>
						<Panel flush className={styles.sticky}>
							<CallTabs
								tabs={SIDE_TABS}
								active={space.view.tab}
								onSelect={space.view.setTab}
								panels={panels}
								idPrefix={SIDE_ID}
							/>
						</Panel>
					</div>
				)}
			</div>
			<OverrideDialog callId={call.id} item={space.view.editing} onClose={space.view.closeEditor} />
		</>
	);
};
