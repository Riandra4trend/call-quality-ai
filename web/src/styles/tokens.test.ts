import { CVD, contrast, deltaE } from "#/lib/color/vision";
import tokensCss from "./tokens.css?raw";

const TOKEN = /--(color-[a-z0-9-]+):\s*(#[0-9a-f]{6})/gi;
const tokens = Object.fromEntries(
	[...tokensCss.matchAll(TOKEN)].map((found) => [found[1], found[2]]),
);
const color = (name: string): string => {
	const value = tokens[name];
	if (value === undefined) {
		throw new Error(name);
	}
	return value;
};

const AA_TEXT = 4.5;
const MARK = 3;
const CVD_TARGET = 8;
const NORMAL_FLOOR = 15;

describe("design tokens", (): void => {
	it("defines the brief's colours exactly", (): void => {
		expect(color("color-bg")).toBe("#f8fafc");
		expect(color("color-ink")).toBe("#0f172a");
		expect(color("color-primary")).toBe("#0e7490");
		expect(color("color-agent")).toBe("#2563eb");
		expect(color("color-customer")).toBe("#be185d");
		expect(color("color-pass")).toBe("#15803d");
		expect(color("color-flag")).toBe("#b91c1c");
		expect(color("color-attention")).toBe("#b45309");
	});

	it.each([
		"color-ink",
		"color-ink-2",
		"color-ink-3",
		"color-primary",
		"color-agent",
		"color-customer",
		"color-pass",
		"color-flag",
		"color-attention",
	])("%s reads as text on the page and on panels (WCAG AA)", (name: string): void => {
		expect(contrast(color(name), color("color-bg"))).toBeGreaterThanOrEqual(AA_TEXT);
		expect(contrast(color(name), color("color-surface"))).toBeGreaterThanOrEqual(AA_TEXT);
	});

	it.each([
		["color-pass", "color-pass-soft"],
		["color-flag", "color-flag-soft"],
		["color-attention", "color-attention-soft"],
		["color-agent", "color-agent-soft"],
		["color-customer", "color-customer-soft"],
		["color-primary", "color-primary-soft"],
	])("%s stays legible on its own tint", (ink: string, tint: string): void => {
		expect(contrast(color(ink), color(tint))).toBeGreaterThanOrEqual(AA_TEXT);
	});

	it("keeps the two speakers apart for every reader", (): void => {
		const agent = color("color-agent");
		const customer = color("color-customer");
		expect(deltaE(agent, customer)).toBeGreaterThanOrEqual(NORMAL_FLOOR);
		expect(deltaE(agent, customer, CVD.PROTAN)).toBeGreaterThanOrEqual(CVD_TARGET);
		expect(deltaE(agent, customer, CVD.DEUTAN)).toBeGreaterThanOrEqual(CVD_TARGET);
		expect(contrast(agent, color("color-surface"))).toBeGreaterThanOrEqual(MARK);
	});

	it("shows why status needs an icon and a word: pass and flag collapse for red-green readers", (): void => {
		expect(deltaE(color("color-pass"), color("color-flag"), CVD.DEUTAN)).toBeLessThan(CVD_TARGET);
		expect(deltaE(color("color-flag"), color("color-customer"))).toBeLessThan(NORMAL_FLOOR);
	});
});
