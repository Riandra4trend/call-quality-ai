import { match } from "ts-pattern";
import { STORAGE_KEY } from "#/shared/app";

export const LOCALE = { EN: "en", ID: "id" } as const;
export type TLocale = (typeof LOCALE)[keyof typeof LOCALE];

export type TMessages<T> = {
	readonly [K in keyof T]: T[K] extends string ? string : TMessages<T[K]>;
};

const isLocale = (value: string | null): value is TLocale =>
	value === LOCALE.EN || value === LOCALE.ID;

export const readLocale = (): TLocale => {
	try {
		const stored = window.localStorage.getItem(STORAGE_KEY.LOCALE);
		return isLocale(stored) ? stored : LOCALE.EN;
	} catch {
		return LOCALE.EN;
	}
};

export const ACTIVE_LOCALE: TLocale = readLocale();

export const saveLocale = (locale: TLocale): void => {
	try {
		window.localStorage.setItem(STORAGE_KEY.LOCALE, locale);
	} catch {
		return;
	}
};

export const localized = <T>(
	en: T,
	id: TMessages<T>,
	locale: TLocale = ACTIVE_LOCALE,
): TMessages<T> =>
	match(locale)
		.with(LOCALE.ID, (): TMessages<T> => id)
		.otherwise((): TMessages<T> => en as TMessages<T>);

const PLACEHOLDER = /\{(\w+)\}/g;

export const fill = (template: string, values: Record<string, string | number>): string =>
	template.replace(PLACEHOLDER, (whole: string, key: string): string =>
		key in values ? String(values[key]) : whole,
	);
