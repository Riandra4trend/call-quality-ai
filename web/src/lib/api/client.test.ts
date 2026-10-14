import { afterEach, describe, expect, it, vi } from "vitest";
import { API_ERROR_CODE, HEADER } from "#/shared/api";
import { api, withQuery } from "./client";
import { EApiError, isFieldErrors } from "./errors";

const envelope = {
	error: { code: "same_status", message: "x", details: { status: "pass" }, request_id: "req42" },
};

afterEach((): void => {
	vi.unstubAllGlobals();
});

describe("api client", (): void => {
	it("turns the error envelope into an EApiError with the code and request id", async (): Promise<void> => {
		vi.stubGlobal(
			"fetch",
			vi.fn(async (): Promise<Response> => new Response(JSON.stringify(envelope), { status: 409 })),
		);
		const failure = await api.post("/api/calls/x/review", {}).catch((error: unknown) => error);
		expect(failure).toBeInstanceOf(EApiError);
		expect(failure).toMatchObject({
			code: API_ERROR_CODE.SAME_STATUS,
			requestId: "req42",
			status: 409,
		});
	});

	it("reports an unreachable server as a network error", async (): Promise<void> => {
		vi.stubGlobal(
			"fetch",
			vi.fn(async (): Promise<Response> => {
				throw new TypeError("offline");
			}),
		);
		await expect(api.get("/api/calls")).rejects.toMatchObject({ code: API_ERROR_CODE.NETWORK });
	});

	it("sends the reviewer header and a JSON body", async (): Promise<void> => {
		const fetchMock = vi.fn(
			async (_input: RequestInfo | URL, _init?: RequestInit): Promise<Response> =>
				new Response("{}"),
		);
		vi.stubGlobal("fetch", fetchMock);
		await api.post("/api/calls/x/review", { reopen: true }, { [HEADER.REVIEWER]: "Dewi Lestari" });
		const init = fetchMock.mock.calls[0]?.[1];
		expect(init?.headers).toEqual({
			[HEADER.REVIEWER]: "Dewi Lestari",
			[HEADER.CONTENT_TYPE]: "application/json",
		});
		expect(init?.body).toBe(JSON.stringify({ reopen: true }));
	});

	it("drops empty query values", (): void => {
		expect(withQuery("/api/calls", { q: "", page: 2, team: undefined })).toBe("/api/calls?page=2");
		expect(withQuery("/api/calls", {})).toBe("/api/calls");
	});

	it("recognises field errors", (): void => {
		expect(isFieldErrors([{ loc: "body.reason", msg: "too short" }])).toBe(true);
		expect(isFieldErrors({ items: [] })).toBe(false);
	});
});
