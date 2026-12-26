"""MCP server with exactly one read-only tool, get_next_meeting (T-20).

Run it with `python dev.py mcp`. It listens on 127.0.0.1 only and reads the meetings file
again on every call, so a change made by `dev.py set-meeting` shows on the next call.
"""

import logging
import os
import sys
from datetime import UTC, datetime
from uuid import uuid4

from mcp.server.mcpserver import MCPServer
from mcp_types import CallToolResult, TextContent, ToolAnnotations
from pydantic import ValidationError

from mcp_server import meetings

HOST = "127.0.0.1"
DEFAULT_PORT = 8765
TOOL = "get_next_meeting"

logger = logging.getLogger(__name__)
server = MCPServer("legal-desk-meetings")


def _result(payload: dict, *, error: bool = False) -> CallToolResult:
    text = TextContent(type="text", text=str(payload))
    return CallToolResult(content=[text], structured_content=payload, is_error=error)


def _error(code: str) -> CallToolResult:
    return _result({"status": "ERROR", "code": code}, error=True)


@server.tool(
    name=TOOL,
    description="Read the next meeting for one case (A-101 or B-202). Read-only.",
    annotations=ToolAnnotations(
        title="Next meeting",
        read_only_hint=True,
        destructive_hint=False,
        idempotent_hint=True,
        open_world_hint=False,
    ),
)
def get_next_meeting(case_id: str) -> CallToolResult:
    """Return SCHEDULED or NO_MEETING with a new read ID, or an explicit error."""
    if case_id not in meetings.CASES:
        return _error("UNKNOWN_CASE")
    try:
        data = meetings.load(meetings.meetings_file())
    except (OSError, ValueError, ValidationError):
        logger.exception("Meetings file could not be read")
        return _error("INVALID_MEETINGS_FILE")
    read = {
        "case_id": case_id,
        "read_id": uuid4().hex,
        "read_at": datetime.now(UTC).isoformat(),
    }
    meeting = data[case_id]
    if meeting is None:
        return _result({"status": "NO_MEETING", **read})
    return _result(
        {
            "status": "SCHEDULED",
            **read,
            "starts_at": meeting.starts_at.isoformat(),
            "timezone": meeting.timezone,
        }
    )


def main() -> None:
    logging.basicConfig(level=logging.INFO)
    port = int(os.environ.get("LEGAL_DESK_MCP_PORT", DEFAULT_PORT))
    print(f"Meeting server on http://{HOST}:{port}/mcp, file {meetings.meetings_file()}")
    sys.stdout.flush()
    server.run("streamable-http", host=HOST, port=port, stateless_http=True, json_response=True)


if __name__ == "__main__":
    main()
