"""Local application. The example-only API lives in backend.stub.app."""

import os
import re
import socket
from contextlib import asynccontextmanager
from pathlib import Path
from urllib.parse import urlparse
from uuid import uuid4

from fastapi import FastAPI, HTTPException
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from fastapi.staticfiles import StaticFiles
from starlette.concurrency import run_in_threadpool
from starlette.middleware.trustedhost import TrustedHostMiddleware

from backend import mcp_client
from backend import schemas as s
from backend.errors import ERRORS
from backend.kb import public
from backend.kb.anchored import retrieve_anchored
from backend.kb.bge import BGEReranker
from backend.kb.bge_files import verified_folder
from backend.kb.contextual import retrieve_contextual
from backend.kb.guarded import retrieve_guarded
from backend.kb.hybrid_gate import retrieve_case
from backend.kb.index import CaseIndex, LocalEmbedder
from backend.kb.ingestion import ingest
from backend.kb.public_search import PublicIndex
from backend.kb.relevance import CASE_SETTINGS, retrieve
from backend.kb.rerank import retrieve_reranked
from backend.kb.resolver import ResolutionError
from backend.rag.answer import case_answer, public_answer
from backend.rag.evidence_only import omit_documents
from backend.rag.generation import configured_mode

ROOT = Path(__file__).resolve().parents[1]
MEETING = re.compile(r"(?:^|\s)ו?(?:ה?פגיש(?:ה|ות|ת)|meeting|appointment)\b", re.IGNORECASE)
ONLY = re.compile(
    r"(?:מתי|מה|יום|שעה|האם|יש|הבא(?:ה|ות)?|ה?מועד|ה?תאריך|של|לי|עם|הלקוח(?:ה)?|בתיק|לנו|נקבעה|ב?איזה|באיזו|בשעה|next|is|the|when|my)",
    re.IGNORECASE,
)


def split_question(question):
    match = MEETING.search(question)
    if not match:
        return question, False
    rest = MEETING.sub(" ", question).strip()
    if all(ONLY.fullmatch(w) for w in re.findall(r"\w+", rest)):
        return None, True
    parts = re.split(r"\s*[,?]\s*|\s+ו(?=מתי|מה|האם|באיז|כמה|מי)", question)
    docs = [p.strip() for p in parts if p.strip() and not MEETING.search(p)]
    return (" ".join(docs) + "?" if docs else question), True


def source(record):
    return {
        "chunk_id": record.passage_id,
        "publisher": record.publisher,
        "page_title": record.title,
        "url": record.url,
        "section": record.section,
        "bullet": record.bullet,
        "access_date": record.access_date,
        "license_note": record.license_note,
    }


class Service:
    def __init__(self, encoder):
        self.experimental = os.getenv("LEGAL_DESK_EXPERIMENTAL_RETRIEVAL") == "1"
        self.reranker = None
        self.bge_mode = os.getenv("LEGAL_DESK_BGE", "0")
        if self.bge_mode not in ("0", "1", "context", "guarded", "semantic"):
            raise ValueError("Expected LEGAL_DESK_BGE = 0, 1, context, guarded or semantic")
        if self.bge_mode != "0":
            if self.experimental:
                raise ValueError("Select one case retrieval experiment")
            self.reranker = BGEReranker(verified_folder())
        self.chunks = ingest(ROOT / "data/mock/cases")
        self.index = CaseIndex(encoder, header=CASE_SETTINGS.header)
        self.index.build(self.chunks)
        self.state = public.load(ROOT / "data/public")
        self.general = PublicIndex(self.state, encoder)

    def collections(self):
        loaded = [source(p.record) for p in self.state.passages]
        missing = [
            dict(
                **source(self.state.records[k]),
                reason="INVALID" if k in self.state.invalid else "MISSING",
            )
            for k in (*self.state.missing, *self.state.invalid)
        ]
        steps = ["בדקו את קובצי המקורות לפי sources.md והפעילו מחדש את השירות."] if missing else []
        return s.CollectionsResponse(
            is_stub=False,
            cases=[
                {"collection": "case:" + c, "case_id": c}
                for c in sorted({p.case_id for p in self.chunks})
            ],
            public={
                "collection": "public",
                "status": self.state.status.upper(),
                "loaded": loaded,
                "missing": missing,
                "notice": self.state.notice,
                "recovery_steps": steps,
            },
        )

    def inventory(self, collection):
        return [p for p in self.chunks if p.collection == collection]

    def documents(self, collection, question, mode, **transport):
        if collection == "public":
            result = self.general.search(question)
            passages = [
                s.RetrievedPublicPassage(
                    **source(h.chunk.record),
                    text=h.chunk.text,
                    score=h.fused,
                    passed_relevance=h in result.selected,
                )
                for h in result.retrieved
            ]
            return public_answer(passages, question, mode, **transport)
        if self.reranker is not None:
            rank = {
                "context": retrieve_contextual,
                "guarded": retrieve_guarded,
                "semantic": retrieve_anchored,
                "1": retrieve_reranked,
            }[self.bge_mode]
            hits, selected, _ = rank(self.index, collection, question, self.reranker)
        elif self.experimental:
            hits, selected, _ = retrieve_case(self.index, collection, question)
        else:
            hits, selected, _ = retrieve(self.index, collection, question, CASE_SETTINGS)
        return case_answer(
            collection, hits, selected, self.inventory(collection), question, mode, **transport
        )


def summary(p):
    return {key: getattr(p, key) for key in s.DocumentItem.model_fields}


def error(code):
    status, message = ERRORS[code]
    return JSONResponse(
        {"is_stub": False, "request_id": str(uuid4()), "error": {"code": code, "message": message}},
        status_code=status,
    )


def create_app(encoder=None, *, capture=None):
    @asynccontextmanager
    async def lifespan(app):
        app.state.service = Service(
            encoder if encoder is not None else LocalEmbedder(CASE_SETTINGS.model)
        )
        yield

    app = FastAPI(title="Legal Desk", lifespan=lifespan)
    app.add_middleware(
        TrustedHostMiddleware, allowed_hosts=["127.0.0.1", "localhost", "testserver", "[::1]"]
    )

    @app.middleware("http")
    async def restrict_ask(request, call_next):
        if request.method == "POST" and request.url.path == "/api/ask":
            length = request.headers.get("content-length", "")
            if not length.isdecimal() or len(length) > 6 or int(length) > 8192:
                return error("INVALID_REQUEST")
            if request.headers.get("content-type", "").split(";")[0].strip() != "application/json":
                return error("INVALID_REQUEST")
        return await call_next(request)

    @app.exception_handler(RequestValidationError)
    async def invalid(request, exc):
        fields = {e["loc"][-1] for e in exc.errors() if e["loc"]}
        return error(
            "INVALID_COLLECTION"
            if "collection" in fields
            else "INVALID_QUESTION"
            if "question" in fields
            else "INVALID_REQUEST"
        )

    @app.exception_handler(ResolutionError)
    async def scope_error(request, exc):
        return error("SCOPE_CHECK_FAILED")

    @app.exception_handler(HTTPException)
    async def http_error(request, exc):
        return error(exc.detail if exc.detail in ERRORS else "NOT_FOUND")

    @app.exception_handler(Exception)
    async def failed(request, exc):
        return error("INTERNAL_ERROR")

    @app.get("/api/health")
    def health() -> s.HealthResponse:
        index = app.state.service.index
        server = urlparse(mcp_client.server_url())
        try:
            with socket.create_connection((server.hostname, server.port), timeout=0.3):
                status = "REACHABLE"
        except OSError:
            status = "UNAVAILABLE"
        return s.HealthResponse(
            is_stub=False,
            mode=configured_mode(),
            mcp={"status": status},
            index_fingerprint=index.fingerprint,
            index_builds=index.index_builds,
        )

    @app.get("/api/collections")
    def collections() -> s.CollectionsResponse:
        return app.state.service.collections()

    @app.get("/api/documents")
    def documents(collection: s.CaseCollection) -> s.DocumentList:
        items = {p.doc_id: summary(p) for p in app.state.service.inventory(collection)}
        return s.DocumentList(
            is_stub=False, collection=collection, documents=[items[k] for k in sorted(items)]
        )

    @app.get("/api/documents/{doc_id}")
    def document(collection: s.CaseCollection, doc_id: str) -> s.DocumentResponse:
        found = [p for p in app.state.service.inventory(collection) if p.doc_id == doc_id]
        if not found:
            raise HTTPException(404, "DOCUMENT_NOT_FOUND")
        return s.DocumentResponse(
            is_stub=False,
            collection=collection,
            **summary(found[0]),
            passages=[{k: getattr(p, k) for k in s.DocumentPassage.model_fields} for p in found],
        )

    @app.post("/api/ask")
    async def ask(body: s.AskRequest) -> s.AskResponse:
        collection = body.collection
        query, calendar = (
            (body.question, False) if collection == "public" else split_question(body.question)
        )
        mode = configured_mode()
        part = (
            await run_in_threadpool(
                app.state.service.documents, collection, query, mode, capture=capture
            )
            if query
            else omit_documents()
        )
        meeting = await mcp_client.get_next_meeting(collection.split(":")[1]) if calendar else None
        return s.AskResponse(
            is_stub=False,
            request_id=str(uuid4()),
            mode=mode,
            collection=collection,
            generation=part.generation,
            documents=part.documents,
            meeting=meeting,
            evidence=part.evidence,
        )

    bundle = ROOT / "frontend/dist"
    if not (bundle / "index.html").exists():
        bundle = ROOT / "frontend/release"
    if (bundle / "index.html").exists():
        app.mount("/", StaticFiles(directory=bundle, html=True), name="frontend")
    return app


app = create_app()
