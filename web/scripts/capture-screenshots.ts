import { mkdirSync } from "node:fs";
import { fileURLToPath } from "node:url";
import { type Browser, chromium, type Page } from "@playwright/test";
import { overrideReason, pickFlaggedCall, pickParaphrase } from "./screenshot-calls.ts";

const BASE_URL = process.env.WEB_URL ?? "http://localhost:4173";
const OUT_DIR =
	process.env.SCREENSHOT_DIR ?? fileURLToPath(new URL("../../docs/screenshots/", import.meta.url));
const CHANNEL = process.env.PLAYWRIGHT_CHANNEL;
const ONLY = process.env.SCREENSHOT_ONLY;
const VIEWPORT = {
	width: Number(process.env.SCREENSHOT_WIDTH ?? 1440),
	height: Number(process.env.SCREENSHOT_HEIGHT ?? 900),
};
const SETTLE_MS = 900;
const STORAGE = { LOCALE: "callqa.locale", REVIEWER: "callqa.reviewer" } as const;
const LOCALE = process.env.SCREENSHOT_LOCALE ?? "en";
const REVIEWER = "Dewi Lestari";
const LINE_INSET_PX = 8;

const SELECTOR = {
	KPI: "main h1",
	CHART: "main figure svg",
	ROW: "main table tbody tr",
	WAVE: "main [role=slider] svg",
	LINE: "main ol li",
	EVIDENCE: "main button[title^='Play evidence']",
	PAUSE: "main button[aria-label='Pause']",
	ITEM: "main section li",
	OVERRIDE: "button:has-text('Override')",
	DIALOG: "dialog[open]",
	REASON: "dialog[open] textarea",
	TABLE: "main table",
} as const;

type TShot = { file: string; prepare: (page: Page) => Promise<void> };
type TStorage = { locale: string; reviewer: string; keys: typeof STORAGE };
const settle = async (page: Page): Promise<void> => {
	await page.waitForLoadState("networkidle");
	await page.waitForTimeout(SETTLE_MS);
};

/** Scrolls the transcript box, not the window, so the line sits at the top of the box. */
const revealLine = (node: HTMLElement, inset: number): void => {
	const box = node.closest("ol")?.parentElement;
	if (box) {
		box.scrollTop = Math.max(0, node.offsetTop - inset);
	}
};

const SHOTS: TShot[] = [
	{
		file: "01-overview.png",
		prepare: async (page) => {
			await page.goto(`${BASE_URL}/`);
			await page.waitForSelector(SELECTOR.CHART);
			await settle(page);
		},
	},
	{
		file: "02-call-list.png",
		prepare: async (page) => {
			await page.goto(`${BASE_URL}/calls`);
			await page.waitForSelector(SELECTOR.ROW);
			await settle(page);
		},
	},
	{
		file: "03-call-review.png",
		prepare: async (page) => {
			await page.goto(`${BASE_URL}/calls/${await pickFlaggedCall(page.request, BASE_URL)}`);
			await page.waitForSelector(SELECTOR.WAVE);
			await page.waitForSelector(SELECTOR.LINE);
			await page.locator(SELECTOR.EVIDENCE).first().click();
			await page.waitForTimeout(700);
			const pause = page.locator(SELECTOR.PAUSE);
			if (await pause.count()) {
				await pause.first().click();
			}
			await settle(page);
			await page.evaluate((): void => window.scrollTo(0, 0));
		},
	},
	{
		file: "04-override-dialog.png",
		prepare: async (page) => {
			const target = await pickParaphrase(page.request, BASE_URL);
			await page.goto(`${BASE_URL}/calls/${target.callId}`);
			await page.waitForSelector(SELECTOR.WAVE);
			await page.waitForSelector(SELECTOR.LINE);
			await page
				.locator(SELECTOR.LINE, { hasText: target.line.text })
				.evaluate(revealLine, LINE_INSET_PX);
			await page
				.locator(SELECTOR.ITEM, { hasText: target.title })
				.locator(SELECTOR.OVERRIDE)
				.click();
			await page.waitForSelector(SELECTOR.DIALOG);
			await page.fill(SELECTOR.REASON, overrideReason(target.line));
			await settle(page);
			await page.evaluate((): void => window.scrollTo(0, 0));
		},
	},
	{
		file: "05-calibration.png",
		prepare: async (page) => {
			await page.goto(`${BASE_URL}/calibration`);
			await page.waitForSelector(SELECTOR.TABLE);
			await settle(page);
		},
	},
];

const capture = async (browser: Browser): Promise<void> => {
	const page = await browser.newPage({ viewport: VIEWPORT, deviceScaleFactor: 1, locale: "en-GB" });
	await page.addInitScript(
		(storage: TStorage): void => {
			window.localStorage.setItem(storage.keys.LOCALE, storage.locale);
			window.localStorage.setItem(storage.keys.REVIEWER, storage.reviewer);
		},
		{ locale: LOCALE, reviewer: REVIEWER, keys: STORAGE },
	);
	for (const shot of SHOTS) {
		if (!ONLY || ONLY.split(",").some((part) => shot.file.includes(part))) {
			await shot.prepare(page);
			await page.screenshot({ path: `${OUT_DIR}${shot.file}`, animations: "disabled" });
		}
	}
	await page.close();
};

const main = async (): Promise<void> => {
	mkdirSync(OUT_DIR, { recursive: true });
	const browser = await chromium.launch(CHANNEL ? { channel: CHANNEL } : {});
	try {
		await capture(browser);
	} finally {
		await browser.close();
	}
};

await main();
