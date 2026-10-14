import { QueryClient } from "@tanstack/react-query";
import { match } from "ts-pattern";
import { API_ERROR_CODE } from "#/shared/api";
import { EApiError } from "../api/errors";

const STALE_MS = 30_000;
const MAX_RETRIES = 2;
const CLIENT_ERROR = 400;
const SERVER_ERROR = 500;

const retryable = (failures: number, error: unknown): boolean =>
	failures < MAX_RETRIES &&
	match(error)
		.when(
			(value: unknown): value is EApiError => value instanceof EApiError,
			(value: EApiError): boolean =>
				value.code === API_ERROR_CODE.NETWORK ||
				value.status >= SERVER_ERROR ||
				value.status < CLIENT_ERROR,
		)
		.otherwise((): boolean => false);

export const makeQueryClient = (): QueryClient =>
	new QueryClient({
		defaultOptions: {
			queries: { staleTime: STALE_MS, retry: retryable, refetchOnWindowFocus: false },
			mutations: { retry: false },
		},
	});
