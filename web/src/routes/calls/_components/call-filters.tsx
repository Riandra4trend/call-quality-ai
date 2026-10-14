import { A, D } from "@mobily/ts-belt";
import { FilterX } from "lucide-react";
import type { FC, FormEvent, ReactElement } from "react";
import { Button, SearchField, SelectField, type TOption } from "#/components/button";
import { CALLS_MESSAGE } from "#/messages/calls/message";
import { COMMON_MESSAGE } from "#/messages/common/message";
import { STATUS_MESSAGE } from "#/messages/status/message";
import {
	CALL_TYPE,
	OUTCOME,
	OUTCOME_FILTER,
	REVIEW_STATE,
	type TCallType,
	TEAM,
	type TOutcomeFilter,
	type TReviewState,
} from "#/shared/domain";
import { SORT_CHOICE, sortChoice, type TCallSearch, type TSortChoice } from "../_hooks/call-search";
import { type TFilterActions, useSearchBox } from "../_hooks/use-calls";
import styles from "./calls.module.css";

type TFiltersProps = { search: TCallSearch; actions: TFilterActions };

const ANY = "";
const FIELD = {
	SEARCH: "call-search",
	OUTCOME: "call-outcome",
	REVIEW: "call-review",
	TEAM: "call-team",
	TYPE: "call-type",
	SORT: "call-sort",
} as const;
const withAny = (options: TOption[]): TOption[] => [
	{ value: ANY, label: COMMON_MESSAGE.ALL },
	...options,
];

const OUTCOMES = withAny([
	{ value: OUTCOME_FILTER.PASS, label: STATUS_MESSAGE.OUTCOME[OUTCOME.PASS] },
	{ value: OUTCOME_FILTER.FAIL, label: STATUS_MESSAGE.OUTCOME[OUTCOME.FAIL] },
	{ value: OUTCOME_FILTER.CRITICAL, label: CALLS_MESSAGE.CRITICAL_ONLY },
]);
const REVIEWS = withAny([
	...A.map(D.values(REVIEW_STATE), (state: TReviewState) => ({
		value: state,
		label: STATUS_MESSAGE.REVIEW[state],
	})),
]);
const TEAMS = withAny([...A.map(D.values(TEAM), (team: string) => ({ value: team, label: team }))]);
const TYPES = withAny([
	...A.map(D.values(CALL_TYPE), (type: TCallType) => ({
		value: type,
		label: STATUS_MESSAGE.CALL_TYPE[type],
	})),
]);
const SORT_OPTIONS: TOption[] = [
	{ value: SORT_CHOICE.NEWEST, label: CALLS_MESSAGE.SORT_NEWEST },
	{ value: SORT_CHOICE.OLDEST, label: CALLS_MESSAGE.SORT_OLDEST },
	{ value: SORT_CHOICE.LOWEST, label: CALLS_MESSAGE.SORT_LOWEST },
	{ value: SORT_CHOICE.HIGHEST, label: CALLS_MESSAGE.SORT_HIGHEST },
	{ value: SORT_CHOICE.LONGEST, label: CALLS_MESSAGE.SORT_LONGEST },
];

const orUndefined = <T extends string>(value: string): T | undefined =>
	value === ANY ? undefined : (value as T);

export const CallFilters: FC<TFiltersProps> = (props): ReactElement => {
	const [text, setText] = useSearchBox(props.search.q ?? "", (value: string): void =>
		props.actions.set({ q: value || undefined }),
	);
	return (
		<form
			className={styles.filters}
			onSubmit={(event: FormEvent<HTMLFormElement>): void => event.preventDefault()}
		>
			<SearchField
				id={FIELD.SEARCH}
				label={CALLS_MESSAGE.SEARCH}
				placeholder={CALLS_MESSAGE.SEARCH_PLACEHOLDER}
				value={text}
				onChange={setText}
			/>
			<SelectField
				id={FIELD.OUTCOME}
				label={CALLS_MESSAGE.OUTCOME}
				value={props.search.outcome ?? ANY}
				options={OUTCOMES}
				onChange={(value: string): void =>
					props.actions.set({ outcome: orUndefined<TOutcomeFilter>(value) })
				}
			/>
			<SelectField
				id={FIELD.REVIEW}
				label={CALLS_MESSAGE.REVIEW}
				value={props.search.review ?? ANY}
				options={REVIEWS}
				onChange={(value: string): void =>
					props.actions.set({ review: orUndefined<TReviewState>(value) })
				}
			/>
			<SelectField
				id={FIELD.TEAM}
				label={CALLS_MESSAGE.TEAM}
				value={props.search.team ?? ANY}
				options={TEAMS}
				onChange={(value: string): void => props.actions.set({ team: orUndefined(value) })}
			/>
			<SelectField
				id={FIELD.TYPE}
				label={CALLS_MESSAGE.CALL_TYPE}
				value={props.search.type ?? ANY}
				options={TYPES}
				onChange={(value: string): void => props.actions.set({ type: orUndefined(value) })}
			/>
			<SelectField
				id={FIELD.SORT}
				label={CALLS_MESSAGE.SORT}
				value={sortChoice(props.search)}
				options={SORT_OPTIONS}
				onChange={(value: string): void => props.actions.sortBy(value as TSortChoice)}
			/>
			<Button className={styles.clear} onClick={props.actions.clear}>
				<FilterX size={15} aria-hidden="true" />
				{CALLS_MESSAGE.CLEAR}
			</Button>
		</form>
	);
};
