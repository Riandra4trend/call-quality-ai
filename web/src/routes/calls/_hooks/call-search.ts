import { A, D, G } from "@mobily/ts-belt";
import {
	OUTCOME_FILTER,
	REVIEW_STATE,
	SORT_KEY,
	SORT_ORDER,
	type TOutcomeFilter,
	type TReviewState,
	type TSortKey,
	type TSortOrder,
} from "#/shared/domain";

export type TCallSearch = {
	q?: string;
	outcome?: TOutcomeFilter;
	review?: TReviewState;
	team?: string;
	type?: string;
	sort?: TSortKey;
	order?: TSortOrder;
	page?: number;
};

const oneOf = <T extends string>(values: Record<string, T>, value: unknown): T | undefined =>
	G.isString(value) && A.includes(D.values(values), value as T) ? (value as T) : undefined;

const text = (value: unknown): string | undefined =>
	G.isString(value) && value.trim() ? value.trim() : undefined;

const pageOf = (value: unknown): number | undefined => {
	const parsed = Number(value);
	return Number.isInteger(parsed) && parsed > 1 ? parsed : undefined;
};

export const parseCallSearch = (search: Record<string, unknown>): TCallSearch => ({
	q: text(search.q),
	outcome: oneOf(OUTCOME_FILTER, search.outcome),
	review: oneOf(REVIEW_STATE, search.review),
	team: text(search.team),
	type: text(search.type),
	sort: oneOf(SORT_KEY, search.sort),
	order: oneOf(SORT_ORDER, search.order),
	page: pageOf(search.page),
});

export const SORT_CHOICE = {
	NEWEST: "newest",
	OLDEST: "oldest",
	LOWEST: "lowest",
	HIGHEST: "highest",
	LONGEST: "longest",
} as const;
export type TSortChoice = (typeof SORT_CHOICE)[keyof typeof SORT_CHOICE];

export const SORTS: Record<TSortChoice, { sort: TSortKey; order: TSortOrder }> = {
	[SORT_CHOICE.NEWEST]: { sort: SORT_KEY.STARTED_AT, order: SORT_ORDER.DESC },
	[SORT_CHOICE.OLDEST]: { sort: SORT_KEY.STARTED_AT, order: SORT_ORDER.ASC },
	[SORT_CHOICE.LOWEST]: { sort: SORT_KEY.SCORE, order: SORT_ORDER.ASC },
	[SORT_CHOICE.HIGHEST]: { sort: SORT_KEY.SCORE, order: SORT_ORDER.DESC },
	[SORT_CHOICE.LONGEST]: { sort: SORT_KEY.DURATION, order: SORT_ORDER.DESC },
};

export const sortChoice = (search: TCallSearch): TSortChoice => {
	const sort = search.sort ?? SORT_KEY.STARTED_AT;
	const order = search.order ?? SORT_ORDER.DESC;
	const found = A.find(
		D.toPairs(SORTS),
		([, value]) => value.sort === sort && value.order === order,
	);
	return found ? (found[0] as TSortChoice) : SORT_CHOICE.NEWEST;
};
