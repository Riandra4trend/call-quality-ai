import { A, D, G } from "@mobily/ts-belt";
import { APP_EN } from "./app/en";
import { APP_ID } from "./app/id";
import { CALIBRATION_EN } from "./calibration/en";
import { CALIBRATION_ID } from "./calibration/id";
import { CALL_EN } from "./call/en";
import { CALL_ID } from "./call/id";
import { CALLS_EN } from "./calls/en";
import { CALLS_ID } from "./calls/id";
import { COMMON_EN } from "./common/en";
import { COMMON_ID } from "./common/id";
import { ERROR_EN } from "./error/en";
import { ERROR_ID } from "./error/id";
import { fill, LOCALE, localized } from "./locale";
import { OVERVIEW_EN } from "./overview/en";
import { OVERVIEW_ID } from "./overview/id";
import { PLAYER_EN } from "./player/en";
import { PLAYER_ID } from "./player/id";
import { REASON_EN } from "./reason/en";
import { REASON_ID } from "./reason/id";
import { RUBRIC_EN } from "./rubric/en";
import { RUBRIC_ID } from "./rubric/id";
import { STATUS_EN } from "./status/en";
import { STATUS_ID } from "./status/id";

const PAIRS: [string, object, object][] = [
	["app", APP_EN, APP_ID],
	["calibration", CALIBRATION_EN, CALIBRATION_ID],
	["call", CALL_EN, CALL_ID],
	["calls", CALLS_EN, CALLS_ID],
	["common", COMMON_EN, COMMON_ID],
	["error", ERROR_EN, ERROR_ID],
	["overview", OVERVIEW_EN, OVERVIEW_ID],
	["player", PLAYER_EN, PLAYER_ID],
	["reason", REASON_EN, REASON_ID],
	["rubric", RUBRIC_EN, RUBRIC_ID],
	["status", STATUS_EN, STATUS_ID],
];
const PLACEHOLDER = /\{(\w+)\}/g;
const EN_DASH = 0x2013;
const EM_DASH = 0x2014;
const DASHES = new RegExp(`[${String.fromCharCode(EN_DASH)}${String.fromCharCode(EM_DASH)}]`);

const leaves = (value: object, prefix = ""): [string, string][] => [
	...A.flat(
		A.map(D.toPairs(value as Record<string, unknown>), ([key, child]): [string, string][] =>
			G.isString(child)
				? [[`${prefix}${key}`, child]]
				: leaves(child as object, `${prefix}${key}.`),
		),
	),
];

describe("message catalogues", (): void => {
	it.each(PAIRS)(
		"%s has the same keys and placeholders in both languages",
		(_name, en, id): void => {
			const english = Object.fromEntries(leaves(en));
			const indonesian = Object.fromEntries(leaves(id));
			expect(Object.keys(indonesian).sort()).toEqual(Object.keys(english).sort());
			for (const [key, text] of Object.entries(english)) {
				const wanted = [...text.matchAll(PLACEHOLDER)].map((found) => found[1]).sort();
				const got = [...(indonesian[key] ?? "").matchAll(PLACEHOLDER)]
					.map((found) => found[1])
					.sort();
				expect(got, key).toEqual(wanted);
				expect(indonesian[key], key).not.toBe("");
			}
		},
	);

	it.each(PAIRS)("%s has no em or en dashes", (_name, en, id): void => {
		for (const [key, text] of [...leaves(en), ...leaves(id)]) {
			expect(DASHES.test(text), key).toBe(false);
		}
	});

	it("fills placeholders and leaves unknown ones visible", (): void => {
		expect(fill("{count} of {total}", { count: 3, total: 9 })).toBe("3 of 9");
		expect(fill("{missing} here", {})).toBe("{missing} here");
	});

	it("picks the catalogue for a locale", (): void => {
		expect(localized(APP_EN, APP_ID, LOCALE.ID).NAV_CALLS).toBe("Panggilan");
		expect(localized(APP_EN, APP_ID, LOCALE.EN).NAV_CALLS).toBe("Calls");
	});
});
