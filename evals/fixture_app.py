"""CI only. Real API and calendar with a deterministic test encoder."""

import numpy as np

from backend.kb.relevance import CASE_SETTINGS
from backend.main import create_app


class FixtureEncoder:
    name = CASE_SETTINGS.model

    def encode(self, texts):
        return np.array(
            [
                [float("מוקדמת" in text), float("התפטר" in text), float("תשלום" in text), 0.01]
                for text in texts
            ]
        )


app = create_app(FixtureEncoder())
