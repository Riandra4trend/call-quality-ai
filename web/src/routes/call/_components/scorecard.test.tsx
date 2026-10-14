import { render, screen, within } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { describe, expect, it, vi } from "vitest";
import { clock } from "#/lib/format/time";
import { CALL_MESSAGE } from "#/messages/call/message";
import { fill } from "#/messages/locale";
import { STATUS_MESSAGE } from "#/messages/status/message";
import { CATEGORY, ITEM_STATUS, REVIEWERS } from "#/shared/domain";
import { AGENT_LINE, greetingItem, otpItem, VIOLATION } from "#/test/fixtures";
import { Scorecard } from "./scorecard";

const LINES = { [AGENT_LINE.id]: AGENT_LINE };
const REASON = "Listened again: the agent gave the notice in other words.";

describe("Scorecard", (): void => {
	it("puts failed items before passed ones and says each result in words", (): void => {
		render(
			<Scorecard
				items={[greetingItem(), otpItem()]}
				lines={LINES}
				locked={false}
				onPlay={vi.fn()}
				onOverride={vi.fn()}
			/>,
		);
		const group = screen.getByRole("region", {
			name: STATUS_MESSAGE.CATEGORY[CATEGORY.COMPLIANCE],
		});
		const failed = within(group).getByText(otpItem().title);
		const passed = within(group).getByText(greetingItem().title);
		expect(failed.compareDocumentPosition(passed) & Node.DOCUMENT_POSITION_FOLLOWING).toBeTruthy();
		expect(within(group).getByText(STATUS_MESSAGE.ITEM[ITEM_STATUS.FAIL])).toBeInTheDocument();
		expect(within(group).getByText(STATUS_MESSAGE.ITEM[ITEM_STATUS.PASS])).toBeInTheDocument();
	});

	it("plays the evidence a reviewer chooses", async (): Promise<void> => {
		const onPlay = vi.fn();
		render(
			<Scorecard
				items={[otpItem()]}
				lines={LINES}
				locked={false}
				onPlay={onPlay}
				onOverride={vi.fn()}
			/>,
		);
		const title = fill(CALL_MESSAGE.EVIDENCE_AT, { time: clock(VIOLATION.start_s) });
		await userEvent.click(screen.getByTitle(title));
		expect(onPlay).toHaveBeenCalledWith(VIOLATION);
	});

	it("opens an override, unless the review is complete", async (): Promise<void> => {
		const onOverride = vi.fn();
		const view = render(
			<Scorecard
				items={[otpItem()]}
				lines={LINES}
				locked
				onPlay={vi.fn()}
				onOverride={onOverride}
			/>,
		);
		expect(screen.getByRole("button", { name: CALL_MESSAGE.OVERRIDE })).toBeDisabled();
		view.rerender(
			<Scorecard
				items={[otpItem()]}
				lines={LINES}
				locked={false}
				onPlay={vi.fn()}
				onOverride={onOverride}
			/>,
		);
		await userEvent.click(screen.getByRole("button", { name: CALL_MESSAGE.OVERRIDE }));
		expect(onOverride).toHaveBeenCalledWith(otpItem());
	});

	it("keeps the engine's decision beside a reviewer's change", (): void => {
		const changed = otpItem({
			status: ITEM_STATUS.PASS,
			override: {
				from_status: ITEM_STATUS.FAIL,
				to_status: ITEM_STATUS.PASS,
				reason: REASON,
				reviewer: REVIEWERS[0],
				created_at: "2026-10-13T09:00:00Z",
			},
		});
		render(
			<Scorecard
				items={[changed]}
				lines={LINES}
				locked={false}
				onPlay={vi.fn()}
				onOverride={vi.fn()}
			/>,
		);
		const note = `${fill(CALL_MESSAGE.OVERRIDDEN, { reviewer: REVIEWERS[0], reason: REASON })} ${fill(
			CALL_MESSAGE.ENGINE_SAID,
			{ status: STATUS_MESSAGE.ITEM[ITEM_STATUS.FAIL] },
		)}`;
		expect(screen.getByText(note)).toBeInTheDocument();
	});
});
