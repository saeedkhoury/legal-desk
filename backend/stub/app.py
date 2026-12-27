"""FastAPI application. S2 / T-04 serves labelled examples only."""

import logging
from typing import Annotated

from fastapi import Body, FastAPI, Header, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from starlette.exceptions import HTTPException

from backend import examples
from backend.errors import ERRORS, build_error
from backend.schemas import (
    AskRequest,
    AskResponse,
    Collection,
    CollectionsResponse,
    DocumentResponse,
    ErrorCode,
    HealthResponse,
)
from backend.stub.service import (
    GenerationScenario,
    MeetingScenario,
    NoExampleError,
    PublicScenario,
    ScopeCheckError,
    build_answer,
    build_collections,
    build_health,
    find_document,
    new_identity,
)

logger = logging.getLogger(__name__)

STUB_HEADERS = {"X-Legal-Desk-Stub": "true"}
DESCRIPTION = """
**Example-only stub (S2 / T-04).** Every response is a fixed example with `is_stub: true` and the
header `X-Legal-Desk-Stub: true`. There is no search, model call, MCP call or corpus behind it.
Results from this build never count as acceptance passes.

Only the listed example questions are answered. Any other valid question returns 501
`STUB_NO_EXAMPLE`, so a missing example is never mistaken for a missing source.

Optional request headers select an example state. They are not part of the contract and disappear
with the stub:

| Header | Values (default first) |
| --- | --- |
| `X-Stub-Generation` | `keyless`, `live`, `abstained`, `llm_error`, `invalid_output`, `budget_exhausted`, `scope_failure` |
| `X-Stub-Meeting` | `scheduled`, `changed`, `unavailable` |
| `X-Stub-Public` | `partial`, `complete` |
"""

GenerationHeader = Annotated[
    GenerationScenario, Header(alias="X-Stub-Generation", include_in_schema=False)
]
MeetingHeader = Annotated[MeetingScenario, Header(alias="X-Stub-Meeting", include_in_schema=False)]
PublicHeader = Annotated[PublicScenario, Header(alias="X-Stub-Public", include_in_schema=False)]

app = FastAPI(
    title="Legal Desk API (example-only stub)", version="0.1.0-stub", description=DESCRIPTION
)


class ApiError(Exception):
    def __init__(self, code: ErrorCode):
        super().__init__(code)
        self.code = code


def error_response(code: ErrorCode, headers: dict[str, str] | None = None) -> JSONResponse:
    return JSONResponse(
        build_error(code).model_dump(mode="json"),
        status_code=ERRORS[code][0],
        headers={**(headers or {}), **STUB_HEADERS},
    )


@app.middleware("http")
async def label_stub(request: Request, call_next):
    response = await call_next(request)
    response.headers.update(STUB_HEADERS)
    return response


@app.exception_handler(ApiError)
async def handle_api_error(request: Request, error: ApiError) -> JSONResponse:
    return error_response(error.code)


@app.exception_handler(RequestValidationError)
async def handle_invalid_request(request: Request, error: RequestValidationError) -> JSONResponse:
    fields = {item["loc"][-1] for item in error.errors()}
    if "collection" in fields:
        return error_response("INVALID_COLLECTION")
    if "question" in fields:
        return error_response("INVALID_QUESTION")
    return error_response("INVALID_REQUEST")


@app.exception_handler(HTTPException)
async def handle_http_error(request: Request, error: HTTPException) -> JSONResponse:
    codes: dict[int, ErrorCode] = {404: "NOT_FOUND", 405: "METHOD_NOT_ALLOWED"}
    code = codes.get(error.status_code)
    if code is None:
        code = "INVALID_REQUEST" if error.status_code < 500 else "INTERNAL_ERROR"
    return error_response(code, error.headers)


@app.exception_handler(Exception)
async def handle_unexpected_error(request: Request, error: Exception) -> JSONResponse:
    logger.error("Unhandled error", exc_info=error)
    return error_response("INTERNAL_ERROR")


@app.get("/api/health")
def health() -> HealthResponse:
    """Configured mode, MCP status and index state."""
    return build_health()


@app.get(
    "/api/collections",
    responses=examples.errors("INVALID_REQUEST"),
)
def collections(public: PublicHeader = "partial") -> CollectionsResponse:
    """The two cases and the public collection, with loaded and missing public passages."""
    return build_collections(public)


@app.post(
    "/api/ask",
    responses=examples.errors(
        "INVALID_QUESTION",
        "INVALID_COLLECTION",
        "INVALID_REQUEST",
        "SCOPE_CHECK_FAILED",
        "INTERNAL_ERROR",
        "STUB_NO_EXAMPLE",
    ),
)
def ask(
    request: Annotated[AskRequest, Body(openapi_examples=examples.REQUEST_EXAMPLES)],
    generation: GenerationHeader = "keyless",
    meeting: MeetingHeader = "scheduled",
    public: PublicHeader = "partial",
) -> AskResponse:
    """Answer one question in one collection. Retry resends the same request."""
    try:
        return build_answer(request, new_identity(), generation, meeting, public)
    except NoExampleError as error:
        raise ApiError("STUB_NO_EXAMPLE") from error
    except ScopeCheckError as error:
        raise ApiError("SCOPE_CHECK_FAILED") from error


@app.get(
    "/api/documents/{doc_id}",
    responses=examples.errors("DOCUMENT_NOT_FOUND", "INVALID_COLLECTION"),
)
def document(doc_id: str, collection: Collection) -> DocumentResponse:
    """Open a citation by registered ID, only inside its own case."""
    found = find_document(doc_id, collection)
    if found is None:
        raise ApiError("DOCUMENT_NOT_FOUND")
    return found


generate_openapi = app.openapi


def openapi_with_examples() -> dict:
    if app.openapi_schema is None:
        examples.attach_ok_examples(generate_openapi())
    return app.openapi_schema


app.openapi = openapi_with_examples
