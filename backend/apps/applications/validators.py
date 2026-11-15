from django.core.exceptions import ValidationError
from django.core.validators import FileExtensionValidator

# --- rules ---
MAX_UPLOAD_MB = 10
ALLOWED_EXTENSIONS = ["pdf", "jpg", "jpeg", "png", "xlsx", "docx"]

TRANSITIONS = {
    "draft": ["submitted"],
    "submitted": ["doc_review", "declined"],
    "doc_review": ["interview", "inspection_booked", "declined"],
    "interview": ["inspection_booked", "declined"],
    "inspection_booked": ["inspected"],
    "inspected": ["shariah_review", "corrective_action", "declined"],
    "corrective_action": ["inspection_booked", "declined"],
    "shariah_review": ["licensing", "corrective_action", "declined"],
    "licensing": ["certified", "declined"],
    "certified": ["revoked"],
    # declined / revoked are terminal: the business starts a new application
}

REASON_REQUIRED = {"declined", "revoked", "corrective_action"}
REQUIRED_DETAILS = ("declarant", "signed_date")
CONSENT_KEY = "inspection_cost_acknowledged"


class TransitionError(ValueError):
    """Raised when a status change is not allowed."""


# --- field validators ---
validate_file_extension = FileExtensionValidator(ALLOWED_EXTENSIONS)


def validate_file_size(f):
    if f.size > MAX_UPLOAD_MB * 1024 * 1024:
        raise ValidationError(f"File too large (max {MAX_UPLOAD_MB} MB).")


def validate_details(value):
    if not isinstance(value, dict):
        raise ValidationError("Must be a JSON object.")


# --- workflow validators ---
def validate_transition(current, to, reason=""):
    if to not in TRANSITIONS.get(current, []):
        raise TransitionError(f"Cannot move application from {current} to {to}")
    if to in REASON_REQUIRED and not reason.strip():
        raise TransitionError(f"A reason is required to move to {to}")


def validate_ready_to_submit(application):
    if not application.fee_reference:
        raise TransitionError("Application fee has not been paid.")
    missing = [k for k in REQUIRED_DETAILS if not application.details.get(k)]
    if missing:
        raise TransitionError(f"Missing details: {', '.join(missing)}")
    if application.details.get(CONSENT_KEY) is not True:
        raise TransitionError("You must acknowledge the non-refundable preliminary inspection costs.")
    if not application.items.exists():
        raise TransitionError("Add at least one item before submitting.")
    if not application.documents.exists():
        raise TransitionError("Upload at least one document before submitting.")


def validate_ready_to_certify(application):
    if not application.documents.filter(kind="agreement").exists():
        raise TransitionError("Upload the signed licensing agreement before certifying.")