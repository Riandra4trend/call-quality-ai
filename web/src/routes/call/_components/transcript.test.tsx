import { render, screen, within } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { describe, expect, it, vi } from "vitest";
import { preciseClock } from "#/lib/format/time";
import { CALL_MESSAGE } from "#/messages/call/message";
import { fill } from "#/messages/locale";
import { STATUS_MESSAGE } from "#/messages/status/message";
import { PII_KIND, SPEAKER } from "#/shared/domain";
import { AGENT_LINE, CUSTOMER_LINE, QUOTED } from "#/test/fixtures";
import type { TFocus } from "../_hooks/use-call-view";
import { Transcript } from "./transcript";

const NO_FOCUS: TFocus = { lineId: null, highlight: null, key: 0 };
const LINES = [AGENT_LINE, CUSTOMER_LINE];

describe("Transcript", (): void => {
	it("names each speaker in words and shows a redaction as a labelled chip", (): void => {
		render(<Transcript lines={LINES} activeId={null} focus={NO_FOCUS} onPlayFrom={vi.fn()} />);
		const [agent, customer] = screen.getAllByRole("listitem");
		expect(within(agent).getByText(STATUS_MESSAGE.SPEAKER[SPEAKER.AGENT])).toBeInTheDocument();
		expect(
			within(customer).getByText(STATUS_MESSAGE.SPEAKER[SPEAKER.CUSTOMER]),
		).toBeInTheDocument();
		const label = fill(CALL_MESSAGE.REDACTED_LABEL, { kind: STATUS_MESSAGE.PII[PII_KIND.OTP] });
		expect(within(customer).getByText(label)).toBeInTheDocument();
		const [redaction] = CUSTOMER_LINE.redactions;
		expect(customer).not.toHaveTextContent(
			CUSTOMER_LINE.text.slice(redaction.start, redaction.end),
		);
	});

	it("warns only on the line the recogniser was unsure of", (): void => {
		render(<Transcript lines={LINES} activeId={null} focus={NO_FOCUS} onPlayFrom={vi.fn()} />);
		const [agent, customer] = screen.getAllByRole("listitem");
		expect(within(customer).getByText(CALL_MESSAGE.LOW_CONFIDENCE)).toBeInTheDocument();
		expect(within(agent).queryByText(CALL_MESSAGE.LOW_CONFIDENCE)).toBeNull();
	});

	it("plays from a line when its time is chosen", async (): Promise<void> => {
		const onPlayFrom = vi.fn();
		render(<Transcript lines={LINES} activeId={null} focus={NO_FOCUS} onPlayFrom={onPlayFrom} />);
		const time = fill(CALL_MESSAGE.LINE_TIME, { time: preciseClock(CUSTOMER_LINE.start_s) });
		await userEvent.click(screen.getByRole("button", { name: time }));
		expect(onPlayFrom).toHaveBeenCalledWith(CUSTOMER_LINE);
	});

	it("marks the quoted words on the line an evidence jump focused", (): void => {
		const focus: TFocus = { lineId: AGENT_LINE.id, highlight: QUOTED, key: 1 };
		render(<Transcript lines={LINES} activeId={null} focus={focus} onPlayFrom={vi.fn()} />);
		const quoted = AGENT_LINE.text.slice(...QUOTED);
		expect(screen.getByText(quoted).tagName).toBe("MARK");
	});
});
