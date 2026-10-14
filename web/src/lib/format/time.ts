import { match } from "ts-pattern";
import { COMMON_MESSAGE } from "#/messages/common/message";
import { ACTIVE_LOCALE, LOCALE } from "#/messages/locale";

const SECONDS_PER_MINUTE = 60;
const SECONDS_PER_HOUR = 3600;
const TIME_ZONE = "Asia/Jakarta";
const NOON_WIB = "T12:00:00+07:00";
const pad = (value: number): string => String(value).padStart(2, "0");

const tag = (): string =>
	match(ACTIVE_LOCALE)
		.with(LOCALE.ID, (): string => "id-ID")
		.otherwise((): string => "en-GB");

export const clock = (seconds: number): string => {
	const whole = Math.max(0, Math.floor(seconds));
	const hours = Math.floor(whole / SECONDS_PER_HOUR);
	const minutes = Math.floor((whole % SECONDS_PER_HOUR) / SECONDS_PER_MINUTE);
	const rest = whole % SECONDS_PER_MINUTE;
	return hours > 0 ? `${hours}:${pad(minutes)}:${pad(rest)}` : `${minutes}:${pad(rest)}`;
};

export const preciseClock = (seconds: number): string => {
	const tenths = Math.floor((Math.max(0, seconds) % 1) * 10);
	return `${clock(seconds)}.${tenths}`;
};

export const dateTime = (iso: string): string =>
	new Intl.DateTimeFormat(tag(), {
		timeZone: TIME_ZONE,
		day: "numeric",
		month: "short",
		hour: "2-digit",
		minute: "2-digit",
		hour12: false,
	}).format(new Date(iso));

export const day = (iso: string): string =>
	new Intl.DateTimeFormat(tag(), {
		timeZone: TIME_ZONE,
		weekday: "short",
		day: "numeric",
		month: "short",
	}).format(new Date(iso));

export const longDay = (iso: string): string =>
	new Intl.DateTimeFormat(tag(), {
		timeZone: TIME_ZONE,
		day: "numeric",
		month: "long",
		year: "numeric",
	}).format(new Date(iso));

export const dateLabel = (isoDate: string): string => day(`${isoDate}${NOON_WIB}`);

export const notSet = (): string => COMMON_MESSAGE.NOT_SET;
