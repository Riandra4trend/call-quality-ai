import { createRootRoute, createRoute, createRouter } from "@tanstack/react-router";
import { ROUTE } from "#/shared/app";
import { AppShell, NotFound } from "./routes/_components/app-shell";
import { CalibrationPage } from "./routes/calibration/_components/calibration-page";
import { CallPage } from "./routes/call/_components/call-page";
import { CallsPage } from "./routes/calls/_components/calls-page";
import { parseCallSearch } from "./routes/calls/_hooks/call-search";
import { OverviewPage } from "./routes/overview/_components/overview-page";
import { RubricPage } from "./routes/rubric/_components/rubric-page";

const rootRoute = createRootRoute({ component: AppShell, notFoundComponent: NotFound });

const overviewRoute = createRoute({
	getParentRoute: () => rootRoute,
	path: ROUTE.OVERVIEW,
	component: OverviewPage,
});
const callsRoute = createRoute({
	getParentRoute: () => rootRoute,
	path: ROUTE.CALLS,
	component: CallsPage,
	validateSearch: parseCallSearch,
});
const callRoute = createRoute({
	getParentRoute: () => rootRoute,
	path: ROUTE.CALL,
	component: CallPage,
});
const calibrationRoute = createRoute({
	getParentRoute: () => rootRoute,
	path: ROUTE.CALIBRATION,
	component: CalibrationPage,
});
const rubricRoute = createRoute({
	getParentRoute: () => rootRoute,
	path: ROUTE.RUBRIC,
	component: RubricPage,
});

const routeTree = rootRoute.addChildren([
	overviewRoute,
	callsRoute,
	callRoute,
	calibrationRoute,
	rubricRoute,
]);

export const router = createRouter({
	routeTree,
	defaultPreload: "intent",
	scrollRestoration: true,
});

declare module "@tanstack/react-router" {
	interface Register {
		router: typeof router;
	}
}
