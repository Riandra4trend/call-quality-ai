import { A, G } from "@mobily/ts-belt";
import { API_ERROR_CODE, type TApiErrorCode } from "#/shared/api";

type TFieldError = { loc: string; msg: string };

export class EApiError extends Error {
	readonly code: TApiErrorCode | string;
	readonly status: number;
	readonly requestId: string | null;
	readonly details: unknown;

	constructor(
		code: TApiErrorCode | string,
		status: number,
		requestId: string | null,
		details: unknown,
	) {
		super(code);
		this.name = new.target.name;
		this.code = code;
		this.status = status;
		this.requestId = requestId;
		this.details = details;
	}
}

type TEnvelope = { error?: { code?: string; request_id?: string | null; details?: unknown } };

export const isFieldErrors = (details: unknown): details is TFieldError[] =>
	G.isArray(details) && A.every(details, (item: unknown) => G.isObject(item) && "loc" in item);

export const fromEnvelope = (
	status: number,
	payload: unknown,
	header: string | null,
): EApiError => {
	const body = (G.isObject(payload) ? payload : {}) as TEnvelope;
	const code = body.error?.code ?? API_ERROR_CODE.UNKNOWN;
	return new EApiError(code, status, body.error?.request_id ?? header, body.error?.details ?? null);
};

export const networkError = (): EApiError => new EApiError(API_ERROR_CODE.NETWORK, 0, null, null);

export const asApiError = (error: unknown): EApiError =>
	error instanceof EApiError ? error : new EApiError(API_ERROR_CODE.UNKNOWN, 0, null, null);
