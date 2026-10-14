import { G } from "@mobily/ts-belt";
import type { FC, ReactElement } from "react";
import type { TCallDetail } from "#/lib/api/types";
import { percent, seconds } from "#/lib/format/number";
import { CALL_MESSAGE } from "#/messages/call/message";
import { fill } from "#/messages/locale";
import styles from "./conversation.module.css";
import { SentimentChart } from "./sentiment-chart";

type TConversationProps = { call: TCallDetail };

type TFactProps = { label: string; value: string; hint?: string };

const Fact: FC<TFactProps> = (props): ReactElement => (
	<div className={styles.fact}>
		<span className={styles.factLabel}>{props.label}</span>
		<span className={styles.factValue}>{props.value}</span>
		{props.hint ? <span className={styles.factHint}>{props.hint}</span> : null}
	</div>
);

export const ConversationPanel: FC<TConversationProps> = (props): ReactElement => {
	const metrics = props.call.metrics;
	const share = metrics.agent_share;
	return (
		<div>
			<section className={styles.section}>
				<h3 className={styles.subTitle}>{CALL_MESSAGE.TALK_SHARE}</h3>
				{G.isNullable(share) ? (
					<p className={styles.muted}>{CALL_MESSAGE.NEEDS_TWO_LEGS}</p>
				) : (
					<>
						<div className={styles.share} aria-hidden="true">
							<span className={styles.shareAgent} style={{ flexBasis: `${share * 100}%` }} />
							<span
								className={styles.shareCustomer}
								style={{ flexBasis: `${(1 - share) * 100}%` }}
							/>
						</div>
						<div className={styles.legend}>
							<span className={styles.key}>
								<span className={`${styles.swatch} ${styles.agentSwatch}`} />
								{fill(CALL_MESSAGE.AGENT_SHARE, { share: percent(share) })}
							</span>
							<span className={styles.key}>
								<span className={`${styles.swatch} ${styles.customerSwatch}`} />
								{fill(CALL_MESSAGE.CUSTOMER_SHARE, { share: percent(1 - share) })}
							</span>
						</div>
					</>
				)}
				<div className={styles.facts}>
					<Fact label={CALL_MESSAGE.LONGEST_SILENCE} value={seconds(metrics.longest_silence_s)} />
					<Fact label={CALL_MESSAGE.OVERLAP} value={seconds(metrics.overlap_s)} />
					<Fact
						label={CALL_MESSAGE.INTERRUPTIONS}
						value={String(
							(metrics.interruptions_by_agent ?? 0) + (metrics.interruptions_by_customer ?? 0),
						)}
						hint={
							G.isNullable(metrics.interruptions_by_agent)
								? CALL_MESSAGE.NEEDS_TWO_LEGS
								: fill(CALL_MESSAGE.INTERRUPTIONS_VALUE, {
										agent: metrics.interruptions_by_agent,
										customer: metrics.interruptions_by_customer ?? 0,
									})
						}
					/>
				</div>
			</section>
			<section className={styles.section}>
				{props.call.sentiment ? (
					<SentimentChart sentiment={props.call.sentiment} duration={props.call.duration_s} />
				) : (
					<>
						<h3 className={styles.subTitle}>{CALL_MESSAGE.SENTIMENT_TITLE}</h3>
						<p className={styles.muted}>{CALL_MESSAGE.SENTIMENT_NONE}</p>
					</>
				)}
			</section>
		</div>
	);
};
