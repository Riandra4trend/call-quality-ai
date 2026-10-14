import { A } from "@mobily/ts-belt";
import { type UseQueryResult, useQuery } from "@tanstack/react-query";
import { api } from "#/lib/api/client";
import type { TCalibration, TItemAgreement, TKappa } from "#/lib/api/types";
import { kappa } from "#/lib/format/number";
import { CALIBRATION_MESSAGE } from "#/messages/calibration/message";
import { fill } from "#/messages/locale";
import { REASON_MESSAGE } from "#/messages/reason/message";
import { API_PATH, QUERY_KEY } from "#/shared/api";
import { KAPPA_DECISION } from "#/shared/domain";

export const AUTOMATE_AT = 0.8;
export const SUGGEST_AT = 0.6;

export const useCalibration = (): UseQueryResult<TCalibration> =>
	useQuery({
		queryKey: [QUERY_KEY.CALIBRATION],
		queryFn: (): Promise<TCalibration> => api.get<TCalibration>(API_PATH.CALIBRATION),
	});

export const automatedCount = (items: readonly TItemAgreement[]): number =>
	A.filter(items, (item: TItemAgreement) => item.decision === KAPPA_DECISION.AUTOMATE).length;

export const kappaWidth = (kappa: number | null): string =>
	`${Math.max(0, Math.min(1, kappa ?? 0)) * 100}%`;

export const kappaLabel = (result: TKappa): string =>
	fill(CALIBRATION_MESSAGE.KAPPA_VALUE, {
		kappa: kappa(result.kappa),
		band: REASON_MESSAGE.KAPPA_BAND[result.band],
	});
