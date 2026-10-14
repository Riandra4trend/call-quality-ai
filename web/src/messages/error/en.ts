import { API_ERROR_CODE } from "#/shared/api";

export const ERROR_EN = {
	CODE: {
		[API_ERROR_CODE.NETWORK]:
			"The QA service cannot be reached. Check that the API is running, then try again.",
		[API_ERROR_CODE.UNKNOWN]: "Something went wrong.",
		[API_ERROR_CODE.VALIDATION_ERROR]: "Some fields are missing or invalid.",
		[API_ERROR_CODE.REVIEWER_REQUIRED]: "Choose who is reviewing before changing a result.",
		[API_ERROR_CODE.CALL_NOT_FOUND]: "That call does not exist.",
		[API_ERROR_CODE.ITEM_NOT_FOUND]: "That rubric item is not on this call's scorecard.",
		[API_ERROR_CODE.AUDIO_MISSING]: "The redacted recording for this call is not available.",
		[API_ERROR_CODE.SAME_STATUS]: "The item already has that result.",
		[API_ERROR_CODE.ITEMS_PENDING]: "Decide every item waiting for review first.",
		[API_ERROR_CODE.ALREADY_REVIEWED]: "This review is complete. Reopen it to change a result.",
		[API_ERROR_CODE.NOT_REVIEWED]: "This review is not complete, so it cannot be reopened.",
		[API_ERROR_CODE.NO_CALIBRATION]:
			"No calibration has been run yet. Run the seed or calibrate command.",
		[API_ERROR_CODE.INTERNAL_ERROR]: "Something went wrong on our side.",
	},
} as const;
