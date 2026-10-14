import { A } from "@mobily/ts-belt";
import { TriangleAlert } from "lucide-react";
import type { FC, ReactElement } from "react";
import type { TCallDetail } from "#/lib/api/types";
import { CALL_MESSAGE } from "#/messages/call/message";
import { reviewReasons } from "../_hooks/scorecard-view";
import styles from "./call.module.css";

type TReviewBannerProps = { call: TCallDetail };

export const ReviewBanner: FC<TReviewBannerProps> = (props): ReactElement => (
	<div className={styles.banner} role="note">
		<TriangleAlert size={18} aria-hidden="true" />
		<div>
			<p className={styles.bannerTitle}>{CALL_MESSAGE.REVIEW_NEEDED}</p>
			<ul className={styles.bannerList}>
				{A.map(reviewReasons(props.call), (reason: string) => (
					<li key={reason}>{reason}</li>
				))}
			</ul>
		</div>
	</div>
);
