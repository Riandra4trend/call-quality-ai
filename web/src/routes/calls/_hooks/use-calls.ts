import { D } from "@mobily/ts-belt";
import { keepPreviousData, type UseQueryResult, useQuery } from "@tanstack/react-query";
import { getRouteApi } from "@tanstack/react-router";
import { useEffect, useState } from "react";
import { api } from "#/lib/api/client";
import type { TCallPage } from "#/lib/api/types";
import { API_PATH, QUERY_KEY } from "#/shared/api";
import { ROUTE } from "#/shared/app";
import { PAGE_SIZE } from "#/shared/domain";
import { SORTS, type TCallSearch, type TSortChoice } from "./call-search";

const routeApi = getRouteApi(ROUTE.CALLS);
const SEARCH_DELAY_MS = 300;

const toQuery = (search: TCallSearch): Record<string, string | number | undefined> => ({
	q: search.q,
	outcome: search.outcome,
	review_state: search.review,
	team: search.team,
	call_type: search.type,
	sort: search.sort,
	order: search.order,
	page: search.page ?? 1,
	page_size: PAGE_SIZE,
});

export const useCallSearch = (): TCallSearch => routeApi.useSearch();

export const useCalls = (search: TCallSearch): UseQueryResult<TCallPage> =>
	useQuery({
		queryKey: [QUERY_KEY.CALLS, search],
		queryFn: (): Promise<TCallPage> => api.get<TCallPage>(API_PATH.CALLS, toQuery(search)),
		placeholderData: keepPreviousData,
	});

export type TFilterActions = {
	set: (changes: Partial<TCallSearch>) => void;
	sortBy: (choice: TSortChoice) => void;
	clear: () => void;
	goTo: (page: number) => void;
};

export const useFilterActions = (): TFilterActions => {
	const navigate = routeApi.useNavigate();
	const update = (changes: Partial<TCallSearch>): void => {
		void navigate({ search: (previous: TCallSearch): TCallSearch => D.merge(previous, changes) });
	};
	return {
		set: (changes: Partial<TCallSearch>): void => update({ ...changes, page: undefined }),
		sortBy: (choice: TSortChoice): void => update({ ...SORTS[choice], page: undefined }),
		clear: (): void => {
			void navigate({ search: {} });
		},
		goTo: (page: number): void => update({ page: page > 1 ? page : undefined }),
	};
};

export const useSearchBox = (
	initial: string,
	onSettle: (value: string) => void,
): [string, (value: string) => void] => {
	const [value, setValue] = useState(initial);
	useEffect((): (() => void) => {
		const timer = window.setTimeout((): void => {
			if (value.trim() !== initial) {
				onSettle(value.trim());
			}
		}, SEARCH_DELAY_MS);
		return (): void => window.clearTimeout(timer);
	}, [value]);
	useEffect((): void => setValue(initial), [initial]);
	return [value, setValue];
};

export const pageCount = (total: number): number => Math.max(1, Math.ceil(total / PAGE_SIZE));
