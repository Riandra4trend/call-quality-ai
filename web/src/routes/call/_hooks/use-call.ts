import {
	type UseMutationResult,
	type UseQueryResult,
	useMutation,
	useQuery,
	useQueryClient,
} from "@tanstack/react-query";
import { getRouteApi } from "@tanstack/react-router";
import { useRef } from "react";
import { api } from "#/lib/api/client";
import type { TAuditEntry, TCallDetail, TOverrideInput, TWaveform } from "#/lib/api/types";
import {
	auditPath,
	callPath,
	HEADER,
	overridePath,
	playbackPath,
	QUERY_KEY,
	reviewPath,
	waveformPath,
} from "#/shared/api";
import { ROUTE } from "#/shared/app";
import { currentReviewer } from "../../_hooks/use-reviewer";

const routeApi = getRouteApi(ROUTE.CALL);

export const useCallId = (): string => routeApi.useParams().callId;

export const useCall = (id: string): UseQueryResult<TCallDetail> =>
	useQuery({
		queryKey: [QUERY_KEY.CALL, id],
		queryFn: (): Promise<TCallDetail> => api.get<TCallDetail>(callPath(id)),
	});

export const useWaveform = (id: string): UseQueryResult<TWaveform> =>
	useQuery({
		queryKey: [QUERY_KEY.WAVEFORM, id],
		queryFn: (): Promise<TWaveform> => api.get<TWaveform>(waveformPath(id)),
		staleTime: Number.POSITIVE_INFINITY,
	});

export const useAudit = (id: string): UseQueryResult<TAuditEntry[]> =>
	useQuery({
		queryKey: [QUERY_KEY.AUDIT, id],
		queryFn: (): Promise<TAuditEntry[]> => api.get<TAuditEntry[]>(auditPath(id)),
	});

const reviewerHeader = (): Record<string, string> => ({ [HEADER.REVIEWER]: currentReviewer() });

type TOverrideVariables = TOverrideInput & { itemId: string };

const useRefreshAfterWrite = (id: string): ((detail: TCallDetail) => void) => {
	const client = useQueryClient();
	return (detail: TCallDetail): void => {
		client.setQueryData([QUERY_KEY.CALL, id], detail);
		void client.invalidateQueries({ queryKey: [QUERY_KEY.AUDIT, id] });
		void client.invalidateQueries({ queryKey: [QUERY_KEY.CALLS] });
		void client.invalidateQueries({ queryKey: [QUERY_KEY.OVERVIEW] });
	};
};

export const useOverride = (
	id: string,
): UseMutationResult<TCallDetail, Error, TOverrideVariables> => {
	const refresh = useRefreshAfterWrite(id);
	return useMutation({
		mutationFn: (variables: TOverrideVariables): Promise<TCallDetail> =>
			api.post<TCallDetail>(
				overridePath(id, variables.itemId),
				{ status: variables.status, reason: variables.reason },
				reviewerHeader(),
			),
		onSuccess: refresh,
	});
};

export const useReview = (id: string): UseMutationResult<TCallDetail, Error, boolean> => {
	const refresh = useRefreshAfterWrite(id);
	return useMutation({
		mutationFn: (reopen: boolean): Promise<TCallDetail> =>
			api.post<TCallDetail>(reviewPath(id), { reopen }, reviewerHeader()),
		onSuccess: refresh,
	});
};

export const usePlaybackAudit = (id: string): ((position: number) => void) => {
	const client = useQueryClient();
	const sent = useRef(false);
	return (position: number): void => {
		if (sent.current) {
			return;
		}
		sent.current = true;
		void api
			.post(playbackPath(id), { position_s: position }, reviewerHeader())
			.then((): Promise<void> => client.invalidateQueries({ queryKey: [QUERY_KEY.AUDIT, id] }))
			.catch((): void => {
				sent.current = false;
			});
	};
};
