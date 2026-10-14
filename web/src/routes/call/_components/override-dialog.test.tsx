import { QueryClient, QueryClientProvider } from "@tanstack/react-query";
import { render, screen, waitFor } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { afterEach, describe, expect, it, type Mock, vi } from "vitest";
import { CALL_MESSAGE } from "#/messages/call/message";
import { ERROR_MESSAGE } from "#/messages/error/message";
import { STATUS_MESSAGE } from "#/messages/status/message";
import { API_ERROR_CODE, HEADER, overridePath } from "#/shared/api";
import { ITEM_STATUS, OVERRIDE_REASON_MIN, REVIEWERS } from "#/shared/domain";
import { otpItem } from "#/test/fixtures";
import { OverrideDialog } from "./override-dialog";

type TFetch = (path: string, init: RequestInit) => Promise<Response>;

const CALL_ID = "cq_test_0001";
const REASON = "  The customer read the code out before the agent asked.  ";
const REFUSAL = {
	error: { code: API_ERROR_CODE.SAME_STATUS, message: "same", details: {}, request_id: "req1" },
};

const renderDialog = (onClose: () => void): void => {
	const client = new QueryClient({
		defaultOptions: { queries: { retry: false }, mutations: { retry: false } },
	});
	render(
		<QueryClientProvider client={client}>
			<OverrideDialog callId={CALL_ID} item={otpItem()} onClose={onClose} />
		</QueryClientProvider>,
	);
};

const stubFetch = (status: number, body: unknown): Mock<TFetch> => {
	const fetchMock = vi.fn<TFetch>(
		async (): Promise<Response> => new Response(JSON.stringify(body), { status }),
	);
	vi.stubGlobal("fetch", fetchMock);
	return fetchMock;
};

const reasonBox = (): HTMLElement => screen.getByLabelText(CALL_MESSAGE.DIALOG_REASON);
const saveButton = (): HTMLElement =>
	screen.getByRole("button", { name: CALL_MESSAGE.DIALOG_SAVE });

afterEach((): void => {
	vi.unstubAllGlobals();
});

describe("OverrideDialog", (): void => {
	it("suggests the opposite of the engine and needs a reason first", async (): Promise<void> => {
		renderDialog(vi.fn());
		const pass = screen.getByRole("radio", { name: STATUS_MESSAGE.ITEM[ITEM_STATUS.PASS] });
		expect(pass).toBeChecked();
		expect(saveButton()).toBeDisabled();
		await userEvent.type(reasonBox(), "x".repeat(OVERRIDE_REASON_MIN - 1));
		expect(saveButton()).toBeDisabled();
		await userEvent.type(reasonBox(), "x");
		expect(saveButton()).toBeEnabled();
	});

	it("saves the decision and trimmed reason as the reviewer, then closes", async (): Promise<void> => {
		const fetchMock = stubFetch(200, {});
		const onClose = vi.fn();
		renderDialog(onClose);
		const notApplicable = STATUS_MESSAGE.ITEM[ITEM_STATUS.NOT_APPLICABLE];
		await userEvent.click(screen.getByRole("radio", { name: notApplicable }));
		await userEvent.type(reasonBox(), REASON);
		await userEvent.click(saveButton());
		await waitFor((): void => expect(onClose).toHaveBeenCalled());
		const [path, init] = fetchMock.mock.calls[0];
		expect(path).toBe(overridePath(CALL_ID, otpItem().item_id));
		expect(init.headers).toMatchObject({ [HEADER.REVIEWER]: REVIEWERS[0] });
		expect(JSON.parse(String(init.body))).toEqual({
			status: ITEM_STATUS.NOT_APPLICABLE,
			reason: REASON.trim(),
		});
	});

	it("shows the service's refusal and stays open", async (): Promise<void> => {
		stubFetch(409, REFUSAL);
		const onClose = vi.fn();
		renderDialog(onClose);
		await userEvent.type(reasonBox(), REASON);
		await userEvent.click(saveButton());
		const alert = await screen.findByRole("alert");
		expect(alert).toHaveTextContent(ERROR_MESSAGE.CODE[API_ERROR_CODE.SAME_STATUS]);
		expect(onClose).not.toHaveBeenCalled();
	});
});
