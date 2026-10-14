import { useSyncExternalStore } from "react";

const NARROW_QUERY = "(max-width: 960px)";

const query = (): MediaQueryList | null =>
	typeof window !== "undefined" && typeof window.matchMedia === "function"
		? window.matchMedia(NARROW_QUERY)
		: null;

const subscribe = (listener: () => void): (() => void) => {
	const list = query();
	list?.addEventListener("change", listener);
	return (): void => list?.removeEventListener("change", listener);
};

export const useNarrow = (): boolean =>
	useSyncExternalStore(subscribe, (): boolean => query()?.matches ?? false);
