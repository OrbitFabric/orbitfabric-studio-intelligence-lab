"""Optional local CPU ONNX backend; no network access at inference."""
import hashlib
from pathlib import Path
from time import perf_counter

MODEL_ID = "cross-encoder/ms-marco-MiniLM-L6-v2"
REVISION = "eeed17e3bfc6fa06a790f2d12a9501fec587fccf"
MODEL_FILES = ("tokenizer.json", "onnx/model.onnx")


class LocalCrossEncoder:
    def __init__(self, directory):
        import numpy as np
        import onnxruntime as ort
        from tokenizers import Tokenizer
        start = perf_counter()
        directory = Path(directory)
        self.np = np
        self.tokenizer = Tokenizer.from_file(str(directory / MODEL_FILES[0]))
        self.tokenizer.enable_truncation(max_length=256)
        self.tokenizer.enable_padding()
        options = ort.SessionOptions()
        options.intra_op_num_threads = 1
        options.inter_op_num_threads = 1
        self.session = ort.InferenceSession(str(directory / MODEL_FILES[1]), sess_options=options,
                                            providers=["CPUExecutionProvider"])
        self.inputs = {item.name for item in self.session.get_inputs()}
        if not self.inputs <= {"input_ids", "attention_mask", "token_type_ids"} or "input_ids" not in self.inputs:
            raise ValueError("Unexpected ONNX model inputs")
        self.load_seconds = perf_counter() - start
        self.metadata = {"model": MODEL_ID, "revision": REVISION,
                         "provider": self.session.get_providers(),
                         "sha256": {p: hashlib.sha256((directory / p).read_bytes()).hexdigest()
                                    for p in MODEL_FILES},
                         "onnxruntime": ort.__version__, "numpy": np.__version__,
                         "load_seconds": self.load_seconds}

    def score(self, context, passages):
        if not passages:
            return []
        enc = self.tokenizer.encode_batch([(context, p) for p in passages])
        feeds = {"input_ids": [e.ids for e in enc], "attention_mask": [e.attention_mask for e in enc],
                 "token_type_ids": [e.type_ids for e in enc]}
        out = self.session.run(None, {k: self.np.asarray(feeds[k], dtype=self.np.int64) for k in self.inputs})
        if len(out) != 1 or out[0].shape not in {(len(passages),), (len(passages), 1)}:
            raise ValueError("Unexpected ONNX logits shape")
        return out[0].reshape(-1).tolist()
