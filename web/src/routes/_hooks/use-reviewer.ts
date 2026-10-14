import { A } from "@mobily/ts-belt";
import { useSyncExternalStore } from "react";
import { STORAGE_KEY } from "#/shared/app";
import { REVIEWERS } from "#/shared/domain";

type TListener = () => void;

const listeners = new Set<TListener>();
const DEFAULT_REVIEWER: string = REVIEWERS[0];

const isKnown = (name: string | null): name is string =>
	name !== null && A.includes(REVIEWERS as readonly string[], name);

const read = (): string => {
	try {
		const stored = window.localStorage.getItem(STORAGE_KEY.REVIEWER);
		return isKnown(stored) ? stored : DEFAULT_REVIEWER;
	} catch {
		return DEFAULT_REVIEWER;
	}
};

const state = { current: read() };

const write = (name: string): void => {
	state.current = name;
	try {
		window.localStorage.setItem(STORAGE_KEY.REVIEWER, name);
	} catch {
		state.current = name;
	}
	for (const listener of listeners) {
		listener();
	}
};

const subscribe = (listener: TListener): (() => void) => {
	listeners.add(listener);
	return (): void => {
		listeners.delete(listener);
	};
};

export const useReviewer = (): [string, (name: string) => void] => [
	useSyncExternalStore(subscribe, (): string => state.current),
	write,
];

export const currentReviewer = (): string => state.current;
