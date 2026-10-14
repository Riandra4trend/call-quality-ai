import "@testing-library/jest-dom/vitest";

Object.defineProperty(window, "scrollTo", { value: (): void => undefined, writable: true });
Object.defineProperty(window.HTMLMediaElement.prototype, "pause", {
	value: (): void => undefined,
	writable: true,
});

// jsdom has no modal dialogs: opening sets the attribute, closing clears it and fires "close"
const dialog = window.HTMLDialogElement.prototype;
if (typeof dialog.showModal !== "function") {
	Object.defineProperty(dialog, "showModal", {
		value(this: HTMLDialogElement): void {
			this.setAttribute("open", "");
		},
		writable: true,
	});
	Object.defineProperty(dialog, "close", {
		value(this: HTMLDialogElement): void {
			this.removeAttribute("open");
			this.dispatchEvent(new Event("close"));
		},
		writable: true,
	});
}
