import { G } from "@mobily/ts-belt";
import { match } from "ts-pattern";
import { COMMON_MESSAGE } from "#/messages/common/message";
import { ACTIVE_LOCALE, fill, LOCALE } from "#/messages/locale";

const PERCENT = 100;

const tag = (): string =>
	match(ACTIVE_LOCALE)
		.with(LOCALE.ID, (): string => "id-ID")
		.otherwise((): string => "en-GB");

const decimal = (value: number, digits: number): string =>
	new Intl.NumberFormat(tag(), {
		minimumFractionDigits: digits,
		maximumFractionDigits: digits,
	}).format(value);

export const score = (value: number | null): string =>
	G.isNullable(value) ? COMMON_MESSAGE.NOT_SET : decimal(value, 1);

export const percent = (share: number | null, digits = 0): string =>
	G.isNullable(share)
		? COMMON_MESSAGE.NOT_SET
		: fill(COMMON_MESSAGE.PERCENT, { value: decimal(share * PERCENT, digits) });

export const kappa = (value: number | null, digits = 2): string =>
	G.isNullable(value) ? COMMON_MESSAGE.NOT_SET : decimal(value, digits);

export const signed = (value: number): string => `${value > 0 ? "+" : ""}${decimal(value, 2)}`;

export const seconds = (value: number | null, digits = 1): string =>
	G.isNullable(value)
		? COMMON_MESSAGE.NOT_SET
		: fill(COMMON_MESSAGE.SECONDS, { value: decimal(value, digits) });

export const integer = (value: number): string => new Intl.NumberFormat(tag()).format(value);

export const hours = (value: number): string => decimal(value, 1);
