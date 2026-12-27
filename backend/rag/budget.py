"""Reserve integer microdollars before each call, including across checkouts."""

import json
import os
from pathlib import Path
from tempfile import NamedTemporaryFile

from filelock import FileLock

DEV = "claude-haiku-5-5"
FINAL = "claude-sonnet-5-5"
LIMIT = {DEV: 2_000_000, FINAL: 4_000_000}
# Tenths of a dollar per million tokens. Input cap keeps Haiku in its first tier.
RATES = {DEV: (1, 5), FINAL: (20, 100)}


def estimate(model, inputs, outputs):
    if model not in RATES or min(inputs, outputs) < 0:
        raise ValueError("Invalid price or usage")
    a, b = RATES[model]
    return (inputs * a + outputs * b + 9) // 10


class Ledger:
    def __init__(self, root=None):
        path = (
            Path(root or os.getenv("LEGAL_DESK_STATE_DIR") or Path.home() / ".legal-desk")
            .expanduser()
            .resolve()
        )
        if Path(__file__).resolve().parents[2] in (path, *path.parents) or any(
            (x / ".git").exists() for x in (path, *path.parents)
        ):
            raise ValueError("State directory must be outside any checkout")
        path.mkdir(mode=0o700, parents=True, exist_ok=True)
        self.path = path / "spend.json"
        self.lock = FileLock(str(self.path) + ".lock", timeout=5)

    def _update(self, model, delta):
        with self.lock:
            data = (
                json.loads(self.path.read_text(encoding="utf8"))
                if self.path.exists()
                else dict.fromkeys(LIMIT, 0)
            )
            if (
                not isinstance(data, dict)
                or data.keys() != LIMIT.keys()
                or any(type(v) is not int or v < 0 for v in data.values())
            ):
                raise ValueError("Invalid ledger")
            data[model] += delta
            if data[model] < 0:
                raise ValueError("Invalid settlement")
            if delta > 0 and data[model] > LIMIT[model]:
                return False
            with NamedTemporaryFile("w", dir=self.path.parent, delete=False, encoding="utf8") as f:
                json.dump(data, f)
                f.flush()
                os.fsync(f.fileno())
            os.replace(f.name, self.path)
            return True

    def reserve(self, model, amount):
        if type(amount) is not int or amount <= 0:
            raise ValueError("Invalid reservation")
        return self._update(model, amount)

    def settle(self, model, reserved, actual):
        if actual < 0 or reserved <= 0:
            raise ValueError("Invalid usage")
        if not self._update(model, actual - reserved):
            raise ValueError("Usage exceeded reservation")
