"""Retrieve only runtime assets at image build time; never download at inference."""
import os
from huggingface_hub import snapshot_download

MODEL_ID = "MoritzLaurer/deberta-v3-xsmall-zeroshot-v1.1-all-33"
MODEL_REVISION = "262ae02f29173eec1c250f90804dc7edc677dcff"

snapshot_download(
    repo_id=MODEL_ID,
    revision=MODEL_REVISION,
    local_dir=os.environ.get("MODEL_DIR", "/opt/model"),
    allow_patterns=[
        "config.json", "onnx/model_quantized.onnx", "tokenizer.json",
        "tokenizer_config.json", "special_tokens_map.json", "added_tokens.json",
        "spm.model", "README.md", "LICENSE*",
    ],
)
