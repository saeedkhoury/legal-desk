import json
from pathlib import Path

import numpy as np
import pytest

from backend.kb.public import KZ, PublicState, load
from backend.kb.public_search import PublicIndex

ROOT = Path(__file__).resolve().parents[1]


class Constant:
    def encode(self, texts):
        return np.ones((len(texts), 2))


def test_partial_has_no_case_rows_or_duration_answers(tmp_path):
    import shutil

    for path in (ROOT / "data/public").glob("*.md"):
        shutil.copy(path, tmp_path)
    index = PublicIndex(load(tmp_path), Constant())
    cases = json.loads((ROOT / "evals/public.json").read_text(encoding="utf8"))
    for query in cases[KZ]:
        result = index.search(query)
        assert [hit.chunk.chunk_id for hit in result.selected] == [KZ]
        assert all(hit.chunk.case_id is None for hit in result.retrieved)
    for query in cases["negative"]:
        assert not index.search(query).selected


def test_missing_public_cannot_fall_back_to_case():
    index = PublicIndex(PublicState({}, ()), Constant())
    assert not index.search("תיק").retrieved


def test_reject_case_rows_before_embedding():
    state = load(ROOT / "data/public")
    with pytest.raises(ValueError, match="public passages"):
        PublicIndex(PublicState(state.records, (*state.passages, object())), Constant())
