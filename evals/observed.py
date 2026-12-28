"""Only launched by the isolated acceptance runner. Never expose a trace route."""

import json
import os
from pathlib import Path

from backend import main, mcp_client

trace = Path(os.environ["LEGAL_DESK_RUN_TRACE"])
original = main.ingest


def emit(event, value):
    with trace.open("a", encoding="utf8") as stream:
        print(json.dumps([event, value], ensure_ascii=False), file=stream)


def ingest(*args):
    emit("ingest", 1)
    return original(*args)


main.ingest = ingest
app = main.create_app(capture=lambda body: emit("body", body))


@app.middleware("http")
async def observe(request, call_next):
    start = len(mcp_client.CALL_LOG)
    result = await call_next(request)
    for call in list(mcp_client.CALL_LOG)[start:]:
        emit("mcp", [call.case_id, call.outcome, call.read_id])
    return result
