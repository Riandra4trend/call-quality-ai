import { D } from "@mobily/ts-belt";
import { match } from "ts-pattern";
import { APP_VERSION, SERVICE_NAME } from "#/shared/app";

const LEVEL = { INFO: "info", WARN: "warn", ERROR: "error" } as const;
type TLevel = (typeof LEVEL)[keyof typeof LEVEL];
type TFields = Record<string, unknown>;

const MASK = "***";
const SENSITIVE = /token|password|secret|authorization|cookie|name|phone|email|text|quote|reason/i;

const redact = (fields: TFields): TFields =>
	D.mapWithKey(fields, (key, value) =>
		match(SENSITIVE.test(String(key)))
			.with(true, (): unknown => MASK)
			.otherwise((): unknown => value),
	);

const write = (level: TLevel, event: string, fields: TFields): void => {
	const line = JSON.stringify({
		ts: new Date().toISOString(),
		level,
		service: SERVICE_NAME,
		version: APP_VERSION,
		event,
		...redact(fields),
	});
	match(level)
		.with(LEVEL.ERROR, (): void => console.error(line))
		.with(LEVEL.WARN, (): void => console.warn(line))
		.otherwise((): void => console.info(line));
};

export const logger = {
	info: (event: string, fields: TFields = {}): void => write(LEVEL.INFO, event, fields),
	warn: (event: string, fields: TFields = {}): void => write(LEVEL.WARN, event, fields),
	error: (event: string, fields: TFields = {}): void => write(LEVEL.ERROR, event, fields),
};

export const LOG_EVENT = {
	API_FAILED: "api.request_failed",
	AUDIO_FAILED: "player.audio_failed",
	RENDER_FAILED: "ui.render_failed",
} as const;
