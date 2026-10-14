import { A } from "@mobily/ts-belt";
import { type UseQueryResult, useQuery } from "@tanstack/react-query";
import { api } from "#/lib/api/client";
import type { TItemRate, TOverview } from "#/lib/api/insight-types";
import { integer } from "#/lib/format/number";
import { longDay } from "#/lib/format/time";
import { fill } from "#/messages/locale";
import { OVERVIEW_MESSAGE } from "#/messages/overview/message";
import { API_PATH, QUERY_KEY } from "#/shared/api";

const TOP_ITEMS = 8;

export const useOverview = (): UseQueryResult<TOverview> =>
	useQuery({
		queryKey: [QUERY_KEY.OVERVIEW],
		queryFn: (): Promise<TOverview> => api.get<TOverview>(API_PATH.OVERVIEW),
	});

export const worstItems = (items: readonly TItemRate[]): TItemRate[] => [
	...A.take(
		A.sortBy(
			A.filter(items, (item: TItemRate) => item.fail_rate !== null && item.failed > 0),
			(item: TItemRate) => -(item.fail_rate ?? 0),
		),
		TOP_ITEMS,
	),
];

export const failedCalls = (overview: TOverview): number =>
	Math.round(overview.totals.calls * (1 - (overview.totals.pass_rate ?? 1)));

export const overviewSubtitle = (overview: TOverview | undefined): string | undefined => {
	const totals = overview?.totals;
	if (!totals?.first_call || !totals.last_call) {
		return undefined;
	}
	return fill(OVERVIEW_MESSAGE.SUBTITLE, {
		calls: integer(totals.calls),
		from: longDay(totals.first_call),
		to: longDay(totals.last_call),
	});
};
