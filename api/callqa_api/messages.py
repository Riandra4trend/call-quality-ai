"""Every sentence the API sends to a client, and the stable error codes the web app maps to its own copy."""

from __future__ import annotations

from enum import StrEnum


class ErrorCode(StrEnum):
    BAD_REQUEST = "bad_request"
    VALIDATION_ERROR = "validation_error"
    REVIEWER_REQUIRED = "reviewer_required"
    NOT_FOUND = "not_found"
    CALL_NOT_FOUND = "call_not_found"
    ITEM_NOT_FOUND = "item_not_found"
    AUDIO_MISSING = "audio_missing"
    SAME_STATUS = "same_status"
    ITEMS_PENDING = "items_pending"
    ALREADY_REVIEWED = "already_reviewed"
    NOT_REVIEWED = "not_reviewed"
    NO_CALIBRATION = "no_calibration"
    METHOD_NOT_ALLOWED = "method_not_allowed"
    INTERNAL_ERROR = "internal_error"


ERROR_MESSAGE: dict[ErrorCode, str] = {
    ErrorCode.BAD_REQUEST: "The request could not be understood.",
    ErrorCode.VALIDATION_ERROR: "Some fields are missing or invalid.",
    ErrorCode.REVIEWER_REQUIRED: "Choose a reviewer before changing a score.",
    ErrorCode.NOT_FOUND: "That resource does not exist.",
    ErrorCode.CALL_NOT_FOUND: "That call does not exist.",
    ErrorCode.ITEM_NOT_FOUND: "That rubric item is not part of this call's scorecard.",
    ErrorCode.AUDIO_MISSING: "The redacted recording for this call is not available.",
    ErrorCode.SAME_STATUS: "The item already has that result.",
    ErrorCode.ITEMS_PENDING: "Every item waiting for a reviewer needs a decision before the review is complete.",
    ErrorCode.ALREADY_REVIEWED: "This call's review is already complete.",
    ErrorCode.NOT_REVIEWED: "This call's review is not complete, so it cannot be reopened.",
    ErrorCode.NO_CALIBRATION: "No calibration has been run yet. Run the seed or calibrate command.",
    ErrorCode.METHOD_NOT_ALLOWED: "That method is not allowed here.",
    ErrorCode.INTERNAL_ERROR: "Something went wrong on our side. Quote the request id when you report it.",
}


class AuditAction(StrEnum):
    CALL_SCORED = "call.scored"
    ITEM_OVERRIDDEN = "item.overridden"
    REVIEW_COMPLETED = "review.completed"
    REVIEW_REOPENED = "review.reopened"
    AUDIO_PLAYED = "audio.played"


SYSTEM_ACTOR = "system"
HEALTH_OK = "ok"
SERVICE_NAME = "api"
