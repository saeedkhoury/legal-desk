"""Local cross-encoder scores from BAAI bge-reranker-v2-m3 (quantized ONNX, T-12).

The caller supplies a folder of verified files. Nothing is downloaded, and every failure raises.
"""

from pathlib import Path

import numpy as np
import onnxruntime as ort
from tokenizers import Tokenizer

MODEL_FILE = "model_quantized.onnx"
TOKENIZER_FILE = "tokenizer.json"
MAX_TOKENS = 512
THREADS = 4
INPUTS = {"input_ids", "attention_mask"}
OUTPUT = "logits"


class BGEReranker:
    def __init__(self, folder: Path):
        model, tokenizer = folder / MODEL_FILE, folder / TOKENIZER_FILE
        for path in (model, tokenizer):
            if not path.is_file():
                raise FileNotFoundError(f"Missing reranker file: {path}")
        try:
            self.encoder = Tokenizer.from_file(str(tokenizer))
        except Exception as exc:  # tokenizers raises plain Exception.
            raise ValueError(f"Invalid reranker tokenizer: {tokenizer}") from exc
        self.encoder.no_padding()
        # Shorten only the passage. A question that leaves it no room raises.
        self.encoder.enable_truncation(MAX_TOKENS, strategy="only_second")

        options = ort.SessionOptions()
        options.intra_op_num_threads = THREADS
        options.inter_op_num_threads = 1
        try:
            self.session = ort.InferenceSession(
                str(model), sess_options=options, providers=["CPUExecutionProvider"]
            )
        except Exception as exc:  # onnxruntime errors share no public base class.
            raise ValueError(f"Invalid reranker model: {model}") from exc
        inputs = {i.name for i in self.session.get_inputs()}
        outputs = {o.name for o in self.session.get_outputs()}
        if inputs != INPUTS or OUTPUT not in outputs:
            raise ValueError(f"Unexpected reranker signature: {sorted(inputs)}, {sorted(outputs)}")

    def scores(self, question: str, passages: list[str]) -> list[float]:
        """Return one raw logit per passage, in input order. Higher means more relevant."""
        if not isinstance(question, str) or not question.strip():
            raise ValueError("Empty reranker question")
        if isinstance(passages, str) or any(
            not isinstance(p, str) or not p.strip() for p in passages
        ):
            raise ValueError("Reranker passages must be a list of non-empty strings")
        # Dynamic quantization ranges span a whole batch, so batching would let one passage
        # change another's score. Single pairs keep scores independent and need no padding.
        return [self._score(question, p) for p in passages]

    def _score(self, question: str, passage: str) -> float:
        try:
            encoded = self.encoder.encode(question, passage)
        except Exception as exc:
            raise ValueError("Cannot tokenize the reranker pair, question may be too long") from exc
        ids = np.array([encoded.ids], dtype=np.int64)
        mask = np.array([encoded.attention_mask], dtype=np.int64)
        if ids.shape != mask.shape or not 0 < ids.shape[1] <= MAX_TOKENS or not mask.all():
            raise ValueError(f"Invalid reranker input: ids {ids.shape}, mask {mask.shape}")
        try:
            (logits,) = self.session.run([OUTPUT], {"input_ids": ids, "attention_mask": mask})
        except Exception as exc:
            raise RuntimeError("Reranker inference failed") from exc
        logits = np.asarray(logits)
        if logits.shape != (1, 1):
            raise ValueError(f"Unexpected reranker output shape: {logits.shape}")
        value = float(logits[0, 0])
        if not np.isfinite(value):
            raise ValueError("Non-finite reranker score")
        return value
