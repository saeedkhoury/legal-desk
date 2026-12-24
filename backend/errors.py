"""One error envelope for every failure. Messages never repeat the caller's input."""

from uuid import uuid4

from backend.schemas import ErrorCode, ErrorDetail, ErrorResponse

ERRORS: dict[ErrorCode, tuple[int, str]] = {
    "INVALID_REQUEST": (422, "הבקשה אינה תקינה."),
    "INVALID_QUESTION": (422, "יש להזין שאלה באורך של עד 500 תווים."),
    "INVALID_COLLECTION": (422, "יש לבחור תיק או מידע ציבורי מהרשימה."),
    "DOCUMENT_NOT_FOUND": (404, "המסמך אינו קיים באוסף שנבחר."),
    "NOT_FOUND": (404, "הכתובת המבוקשת לא נמצאה."),
    "METHOD_NOT_ALLOWED": (405, "הפעולה אינה נתמכת בכתובת זו."),
    "SCOPE_CHECK_FAILED": (500, "הבקשה נעצרה כי בדיקת שיוך המקורות נכשלה. דבר לא נשלח למודל."),
    "INTERNAL_ERROR": (500, "אירעה שגיאה. אפשר לנסות שוב."),
    "STUB_NO_EXAMPLE": (501, "גרסת הדוגמה תומכת רק בשאלות לדוגמה המפורטות בתיעוד ה־API."),
}


def build_error(code: ErrorCode, request_id: str | None = None) -> ErrorResponse:
    return ErrorResponse(
        is_stub=True,
        request_id=request_id or f"stub-req-{uuid4()}",
        error=ErrorDetail(code=code, message=ERRORS[code][1]),
    )
