"""Download pinned ONNX data explicitly. Runtime never downloads or executes remote code."""

import hashlib
from pathlib import Path
from tempfile import NamedTemporaryFile

import httpx

REVISION = "6f5ff65298512715a1e669753bc754d2bc8f367b"
BASE = f"https://huggingface.co/onnx-community/bge-reranker-v2-m3-ONNX/resolve/{REVISION}"
FOLDER = Path.home() / ".cache" / "legal-desk" / "bge" / REVISION
FILES = {
    "tokenizer.json": (
        17082900,
        "8bf8afbfd11306bd872018c53bfdf2e160a56f8edbcf49933324404791c148d3",
    ),
    "onnx/model_quantized.onnx": (
        570727094,
        "912fc1215c2dbff6499700534bd8d31253af01573861abbfc43afd1fab6cce5d",
    ),
}


def valid(path: Path, size: int, digest: str) -> bool:
    if not path.is_file() or path.stat().st_size != size:
        return False
    with path.open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest() == digest


def verified_folder(*, download=False) -> Path:
    for name, (size, digest) in FILES.items():
        path = FOLDER / Path(name).name
        if valid(path, size, digest):
            continue
        if not download:
            raise RuntimeError("BGE files missing or invalid. Run python -m backend.kb.bge_files")
        FOLDER.mkdir(parents=True, exist_ok=True)
        with NamedTemporaryFile(dir=FOLDER, delete=False) as f:
            tmp = Path(f.name)
        try:
            with (
                httpx.stream(
                    "GET", f"{BASE}/{name}", timeout=90, follow_redirects=True
                ) as response,
                tmp.open("wb") as out,
            ):
                response.raise_for_status()
                for block in response.iter_bytes(1024 * 1024):
                    if out.tell() + len(block) > size:
                        raise ValueError("Oversized reranker file")
                    out.write(block)
            if not valid(tmp, size, digest):
                raise ValueError("Reranker checksum mismatch")
            tmp.replace(path)
        finally:
            tmp.unlink(missing_ok=True)
    return FOLDER


if __name__ == "__main__":
    verified_folder(download=True)
    print("BGE model and tokenizer verified.")
