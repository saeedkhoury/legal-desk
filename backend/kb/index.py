"""Case-only index. The API can reuse one instance across meeting updates."""

import hashlib
import json
from pathlib import Path
from typing import Protocol

import numpy as np

from .ingestion import Chunk


class Embedder(Protocol):
    name: str

    def encode(self, texts: list[str]) -> np.ndarray: ...


class LocalEmbedder:
    def __init__(self, name="sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2"):
        from fastembed import TextEmbedding

        self.name = name
        self.model = TextEmbedding(model_name=name)

    def encode(self, texts):
        return np.stack(list(self.model.embed(texts)))


def digest(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, allow_nan=False).encode()).hexdigest()


class CaseIndex:
    def __init__(self, embedder: Embedder, *, header=False):
        self.embedder = embedder
        self.header = header
        self.index_builds = 0
        self._rows = {}
        self.fingerprint = None

    def rows(self, collection: str):
        if collection not in self._rows:
            raise ValueError("Unknown or unbuilt case collection")
        return self._rows[collection]

    def _prepare(self, chunks: list[Chunk]):
        ordered = sorted(chunks, key=lambda c: (c.collection, c.chunk_id))
        if not ordered or len({c.chunk_id for c in ordered}) != len(ordered):
            raise ValueError("Missing or duplicate chunks")
        source = digest([1, self.embedder.name, self.header, [c.model_dump() for c in ordered]])
        return ordered, source

    def _install(self, chunks, source, vectors, *, expected=None):
        matrix = np.array(vectors, dtype="<f4")  # Own copy, frozen below.
        if (
            matrix.ndim != 2
            or len(matrix) != len(chunks)
            or not matrix.shape[1]
            or not np.isfinite(matrix).all()
        ):
            raise ValueError("Invalid embedding matrix")
        fingerprint = hashlib.sha256(source.encode() + matrix.tobytes()).hexdigest()
        if expected is not None and fingerprint != expected:
            raise ValueError("Damaged index")
        matrix.setflags(write=False)
        rows = {}
        for c, v in zip(chunks, matrix, strict=True):
            rows.setdefault(c.collection, []).append((c, v))
        self._rows = {key: tuple(items) for key, items in rows.items()}
        self._matrix = matrix
        self._source = source
        self.fingerprint = fingerprint

    def build(self, chunks):
        ordered, source = self._prepare(chunks)
        texts = [
            f"{c.case_id} {c.doc_name} p{c.page} §{c.clause}\n{c.text}" if self.header else c.text
            for c in ordered
        ]
        self._install(ordered, source, self.embedder.encode(texts))
        self.index_builds += 1

    def save(self, path: Path):
        if not self.fingerprint:
            raise ValueError("No index to save")
        path.parent.mkdir(parents=True, exist_ok=True)
        data = {
            "source": self._source,
            "fingerprint": self.fingerprint,
            "vectors": self._matrix.tolist(),
            "chunks": [c.model_dump() for rows in self._rows.values() for c, v in rows],
        }
        path.write_text(json.dumps(data, ensure_ascii=False), encoding="utf8")

    def load(self, path: Path, chunks):
        ordered, source = self._prepare(chunks)
        data = json.loads(path.read_text(encoding="utf8"))
        if (
            not isinstance(data, dict)
            or data.get("source") != source
            or data.get("chunks") != [c.model_dump(mode="json") for c in ordered]
            or not isinstance(data.get("fingerprint"), str)
            or not isinstance(data.get("vectors"), list)
        ):
            raise ValueError("Stale or invalid case index")
        self._install(ordered, source, data["vectors"], expected=data["fingerprint"])
