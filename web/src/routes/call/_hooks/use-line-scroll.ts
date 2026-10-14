import { type RefCallback, type RefObject, useEffect, useRef } from "react";
import { match } from "ts-pattern";

export type TRegister = (lineId: string) => RefCallback<HTMLLIElement>;

export type TLineScroll = { register: TRegister; container: RefObject<HTMLDivElement | null> };

const CONTEXT_PX = 56;

export const useLineScroll = (target: string | null, request: number): TLineScroll => {
	const nodes = useRef(new Map<string, HTMLLIElement>());
	const container = useRef<HTMLDivElement | null>(null);
	useEffect((): void => {
		const node = target === null ? undefined : nodes.current.get(target);
		const box = container.current;
		if (node !== undefined && box !== null) {
			box.scrollTop = Math.max(0, node.offsetTop - CONTEXT_PX);
		}
	}, [target, request]);
	return {
		container,
		register:
			(lineId: string): RefCallback<HTMLLIElement> =>
			(node: HTMLLIElement | null): void =>
				match(node)
					.with(null, (): void => {
						nodes.current.delete(lineId);
					})
					.otherwise((element: HTMLLIElement): void => {
						nodes.current.set(lineId, element);
					}),
	};
};
