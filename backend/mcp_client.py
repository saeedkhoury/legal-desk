"""Backend client for the meeting tool (T-21).

Each attempt opens a real MCP session over streamable HTTP and has a time limit. A timeout
or a connection failure is retried once, then the result is UNAVAILABLE. Any other
exception is a bug and propagates. Every attempt is logged with case, duration and outcome.
"""

import logging
import os
import time
from collections import deque
from dataclasses import dataclass
from datetime import datetime
from typing import Literal
from zoneinfo import ZoneInfo

import anyio
import httpx2
from mcp import Client
from pydantic import AwareDatetime, BaseModel, ConfigDict

from backend.schemas import NoMeeting, ScheduledMeeting, UnavailableMeeting

DEFAULT_URL = "http://127.0.0.1:8765/mcp"
TIMEOUT_SECONDS = 3.0
ATTEMPTS = 2  # the first call and one retry
TOOL = "get_next_meeting"
SOURCE = "mcp:get_next_meeting"
ISRAEL = ZoneInfo("Asia/Jerusalem")
UNAVAILABLE_MESSAGE = "שירות הפגישות אינו זמין כרגע. אפשר לנסות שוב."

# Only a timeout or a failed connection is retried. Builtin ConnectionError covers refused,
# reset and aborted connections and broken pipes, but not other OSErrors such as
# PermissionError or FileNotFoundError. httpx2.NetworkError covers connect, read, write and
# close failures, but not protocol errors such as LocalProtocolError.
RETRYABLE = (TimeoutError, ConnectionError, httpx2.TimeoutException, httpx2.NetworkError)

logger = logging.getLogger(__name__)

MeetingResult = ScheduledMeeting | NoMeeting | UnavailableMeeting
Outcome = Literal[
    "SCHEDULED", "NO_MEETING", "UNAVAILABLE_RETRYABLE", "INVALID_MEETINGS_FILE", "ERROR"
]


@dataclass(frozen=True)
class McpCall:
    """One attempt, kept as evidence for the acceptance runner."""

    case_id: str
    attempt: int
    duration_ms: float
    outcome: Outcome
    read_id: str | None
    error: str | None


CALL_LOG: deque[McpCall] = deque(maxlen=500)


class UnknownCaseError(Exception):
    """The server rejected the case. The backend allowlist should make this impossible."""

    def __str__(self) -> str:
        return f"UNKNOWN_CASE: {self.args[0] if self.args else ''}"


class UnexpectedToolReply(Exception):
    """The server returned an error this client does not know. Treated as a bug."""


class _Reply(BaseModel):
    model_config = ConfigDict(extra="forbid")

    status: Literal["SCHEDULED", "NO_MEETING"]
    case_id: str
    read_id: str
    read_at: AwareDatetime
    starts_at: AwareDatetime | None = None
    timezone: Literal["Asia/Jerusalem"] | None = None


def server_url() -> str:
    return os.environ.get("LEGAL_DESK_MCP_URL") or DEFAULT_URL


def _is_retryable(error: BaseException) -> bool:
    """True only if every leaf of an exception (group) is a reachability failure."""
    if isinstance(error, BaseExceptionGroup):
        return all(_is_retryable(inner) for inner in error.exceptions)
    return isinstance(error, RETRYABLE)


def _describe(error: BaseException) -> str:
    """Error type, plus the message for this module's own errors. Never a reply body."""
    if isinstance(error, BaseExceptionGroup):
        return "; ".join(_describe(inner) for inner in error.exceptions)
    if isinstance(error, (UnknownCaseError, UnexpectedToolReply)):
        return f"{type(error).__name__}: {error}"
    return type(error).__name__


async def _call_once(url: str, case_id: str, timeout: float) -> dict:
    with anyio.fail_after(timeout):
        async with Client(url, read_timeout_seconds=timeout) as client:
            result = await client.call_tool(TOOL, {"case_id": case_id})
    return {"is_error": result.is_error, "data": result.structured_content or {}}


def _log(case_id: str, attempt: int, started: float, outcome: Outcome, read_id=None, error=None):
    call = McpCall(
        case_id=case_id,
        attempt=attempt,
        duration_ms=round((time.perf_counter() - started) * 1000, 1),
        outcome=outcome,
        read_id=read_id,
        error=error,
    )
    CALL_LOG.append(call)
    logger.info("mcp_call %s", call)
    return call


def _unavailable() -> UnavailableMeeting:
    return UnavailableMeeting(
        status="UNAVAILABLE", source=SOURCE, message=UNAVAILABLE_MESSAGE, retryable=True
    )


async def get_next_meeting(
    case_id: str, *, url: str | None = None, timeout: float = TIMEOUT_SECONDS
) -> MeetingResult:
    """Ask the meeting server now. Never cached, never reuses an earlier result.

    Each attempt is logged exactly once, after its reply has been fully validated. A
    failed attempt is logged with its error and no read ID. Only timeouts and connection
    failures are retried. Any other exception is logged and then propagates.
    """
    url = url or server_url()
    for attempt in range(1, ATTEMPTS + 1):
        started = time.perf_counter()
        try:
            reply = await _call_once(url, case_id, timeout)
            result, outcome = _interpret(case_id, reply)
        except BaseException as error:
            retry = _is_retryable(error)
            outcome = "UNAVAILABLE_RETRYABLE" if retry else "ERROR"
            _log(case_id, attempt, started, outcome, error=_describe(error))
            if retry:
                continue
            raise
        read_id = getattr(result, "read_id", None)
        error = "INVALID_MEETINGS_FILE" if outcome == "INVALID_MEETINGS_FILE" else None
        _log(case_id, attempt, started, outcome, read_id=read_id, error=error)
        return result
    return _unavailable()


def _interpret(case_id: str, reply: dict) -> tuple[MeetingResult, Outcome]:
    """Turn one tool reply into a result. Raises for anything that is not a valid answer."""
    if reply["is_error"]:
        code = reply["data"].get("code")
        if code == "UNKNOWN_CASE":
            raise UnknownCaseError(case_id)
        if code == "INVALID_MEETINGS_FILE":
            return _unavailable(), "INVALID_MEETINGS_FILE"
        raise UnexpectedToolReply(f"error code {code!r}")
    data = _Reply.model_validate(reply["data"])
    if data.case_id != case_id:
        raise UnexpectedToolReply(f"answer for {data.case_id}, not {case_id}")
    read = {"source": SOURCE, "read_id": data.read_id, "read_at": data.read_at}
    if data.status == "NO_MEETING":
        if data.starts_at is not None or data.timezone is not None:
            raise UnexpectedToolReply("NO_MEETING with a time")
        return NoMeeting(status="NO_MEETING", **read), "NO_MEETING"
    if data.starts_at is None or data.timezone is None:
        raise UnexpectedToolReply("SCHEDULED without a time")
    meeting = ScheduledMeeting(
        status="SCHEDULED",
        starts_at=data.starts_at,
        display=_display(data.starts_at),
        timezone="Asia/Jerusalem",
        **read,
    )
    return meeting, "SCHEDULED"


def _display(starts_at: datetime) -> str:
    """Code formats the date in Israel time. The model never writes it."""
    return starts_at.astimezone(ISRAEL).strftime("%d.%m.%Y %H:%M")
