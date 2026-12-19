# ADR-001: Stack and shape

**Status:** Proposed (needs approval at the Stage 2 gate). **Date:** 2026-12-18. **Deciders:** Saeed Khoury, Lozan Amer, Tamer Ibrahem.

## Context
The brief requires a full stack (a basic UI plus a backend) and lets the team choose languages. The team chose Python and React/Vite at kickoff. The product is local-only, has two cases, about 30 chunks, and no required persistence.

## Decision
- **Modular monolith** backend in Python 3.12 with FastAPI and Pydantic v2. One package `legal_desk` with the modules in `02-architecture.md` section 3.
- **Separate MCP server** package `legal_desk_mcp` in the same repository (ADR-002).
- **Frontend:** React + TypeScript + Vite, RTL-first CSS tokens, self-hosted font, in `frontend/`.
- **One repository, one `pyproject.toml`**, no database in v1.

## Alternatives considered
- TypeScript end to end: one language, but a weaker RAG and MCP story for the team and no advantage for the grader.
- Streamlit or server-rendered UI: faster, but it weakens the "premium Hebrew RTL interface" goal (D-01).
- Separate repositories per service: more overhead for three people and a harder clean clone.
- PostgreSQL or SQLite from day one: nothing in the 7 acceptance tests needs it (stretch S-02 only).

## Consequences
- Easy local run; one language per layer; the OpenAPI contract connects them.
- No persistence means conversation history and login are stretch only.
- The team must keep the module boundaries in section 3 so the meeting path never shares code with the document path.
