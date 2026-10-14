import { A } from "@mobily/ts-belt";
import { ChevronLeft, ChevronRight, SearchX } from "lucide-react";
import type { FC, ReactElement } from "react";
import { Button } from "#/components/button";
import { PageHeader, Panel } from "#/components/panel";
import { EmptyState, ErrorState, LoadingState } from "#/components/states";
import { integer } from "#/lib/format/number";
import { CALLS_MESSAGE } from "#/messages/calls/message";
import { fill } from "#/messages/locale";
import { PAGE_SIZE } from "#/shared/domain";
import { itemTitles, useRubric } from "../../_hooks/use-rubric";
import { pageCount, useCallSearch, useCalls, useFilterActions } from "../_hooks/use-calls";
import { CallCards } from "./call-cards";
import { CallFilters } from "./call-filters";
import { CallTable } from "./call-table";
import styles from "./calls.module.css";

const DEFAULT_PASS = 80;

export const CallsPage: FC = (): ReactElement => {
	const search = useCallSearch();
	const actions = useFilterActions();
	const calls = useCalls(search);
	const rubric = useRubric();
	const page = search.page ?? 1;
	const data = calls.data;
	const pages = pageCount(data?.total ?? 0);
	const passMark = rubric.data?.pass_score ?? DEFAULT_PASS;
	const first = (page - 1) * PAGE_SIZE + 1;
	return (
		<>
			<PageHeader title={CALLS_MESSAGE.TITLE} subtitle={CALLS_MESSAGE.SUBTITLE} />
			<Panel flush>
				<CallFilters search={search} actions={actions} />
				{calls.isError ? (
					<ErrorState error={calls.error} onRetry={(): void => void calls.refetch()} />
				) : null}
				{calls.isPending ? <LoadingState rows={12} /> : null}
				{data && A.isEmpty(data.items) ? (
					<EmptyState
						icon={SearchX}
						title={CALLS_MESSAGE.EMPTY_TITLE}
						body={CALLS_MESSAGE.EMPTY_BODY}
						action={<Button onClick={actions.clear}>{CALLS_MESSAGE.CLEAR}</Button>}
					/>
				) : null}
				{data && !A.isEmpty(data.items) ? (
					<div className={calls.isPlaceholderData ? styles.refreshing : undefined}>
						<CallTable calls={data.items} titles={itemTitles(rubric.data)} passMark={passMark} />
						<CallCards calls={data.items} passMark={passMark} />
						<div className={styles.footer}>
							<span className="tabular">
								{fill(CALLS_MESSAGE.SHOWING, {
									from: integer(first),
									to: integer(first + data.items.length - 1),
									total: integer(data.total),
								})}
							</span>
							<span className={styles.pager}>
								<Button
									iconOnly
									aria-label={CALLS_MESSAGE.PREVIOUS}
									disabled={page <= 1}
									onClick={(): void => actions.goTo(page - 1)}
								>
									<ChevronLeft size={16} aria-hidden="true" />
								</Button>
								<span className="tabular">{fill(CALLS_MESSAGE.PAGE, { page, pages })}</span>
								<Button
									iconOnly
									aria-label={CALLS_MESSAGE.NEXT}
									disabled={page >= pages}
									onClick={(): void => actions.goTo(page + 1)}
								>
									<ChevronRight size={16} aria-hidden="true" />
								</Button>
							</span>
						</div>
					</div>
				) : null}
			</Panel>
		</>
	);
};
