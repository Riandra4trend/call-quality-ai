import { A, D } from "@mobily/ts-belt";
import { type UseQueryResult, useQuery } from "@tanstack/react-query";
import { api } from "#/lib/api/client";
import type { TRubric, TRubricItem } from "#/lib/api/insight-types";
import { API_PATH, QUERY_KEY } from "#/shared/api";

const RUBRIC_STALE_MS = 10 * 60 * 1000;

export const useRubric = (): UseQueryResult<TRubric> =>
	useQuery({
		queryKey: [QUERY_KEY.RUBRIC],
		queryFn: (): Promise<TRubric> => api.get<TRubric>(API_PATH.RUBRIC),
		staleTime: RUBRIC_STALE_MS,
	});

export const itemTitles = (rubric: TRubric | undefined): Record<string, string> =>
	D.fromPairs(
		A.map(rubric?.items ?? [], (item: TRubricItem): [string, string] => [item.id, item.title]),
	);
