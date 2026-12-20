"""TicketRoute: CPU-only, local-inference Gradio service."""
import os
from functools import lru_cache

os.environ.setdefault("GRADIO_ANALYTICS_ENABLED", "False")
os.environ.setdefault("HF_HUB_DISABLE_TELEMETRY", "1")

import gradio as gr
import numpy as np
import onnxruntime as ort
from tokenizers import Tokenizer

from logic import LABELS, MAX_CHARS, format_prediction, validate_input

MODEL_ID = "MoritzLaurer/deberta-v3-xsmall-zeroshot-v1.1-all-33"
MODEL_REVISION = "262ae02f29173eec1c250f90804dc7edc677dcff"

@lru_cache(maxsize=1)
def get_classifier():
    """Load bundled quantized ONNX weights once, using only the CPU provider."""
    from pathlib import Path
    path = Path(os.environ.get("MODEL_DIR", "model"))
    if not path.exists():
        raise RuntimeError("Bundled model directory not found.")
    tokenizer = Tokenizer.from_file(str(path / "tokenizer.json"))
    tokenizer.enable_truncation(max_length=512, strategy="only_first")
    options = ort.SessionOptions()
    options.intra_op_num_threads = 1
    options.inter_op_num_threads = 1
    options.enable_cpu_mem_arena = False
    options.enable_mem_pattern = False
    options.graph_optimization_level = ort.GraphOptimizationLevel.ORT_ENABLE_BASIC
    session = ort.InferenceSession(
        str(path / "onnx" / "model_quantized.onnx"),
        sess_options=options, providers=["CPUExecutionProvider"]
    )
    input_types = {i.name: i.type for i in session.get_inputs()}

    def predict(message, candidate_labels, hypothesis_template, multi_label=False):
        entailment_logits = []
        for label in candidate_labels:
            pair = tokenizer.encode(message, hypothesis_template.format(label))
            values = {"input_ids": pair.ids, "attention_mask": pair.attention_mask,
                      "token_type_ids": pair.type_ids}
            feed = {name: np.asarray([values[name]], dtype=np.int32 if typ == "tensor(int32)" else np.int64)
                    for name, typ in input_types.items()}
            # The model config maps entailment to index 0.
            logits = session.run(None, feed)[0]
            entailment_logits.append(float(logits[0][0]))
        logits = np.asarray(entailment_logits, dtype=np.float64)
        scores = np.exp(logits - logits.max())
        scores /= scores.sum()
        return {"labels": candidate_labels, "scores": scores.tolist()}

    return predict


def classify(message):
    try:
        clean = validate_input(message)
    except ValueError as error:
        return str(error), {}
    try:
        result = get_classifier()(
            clean,
            candidate_labels=list(LABELS),
            hypothesis_template="This customer message is about {}.",
            multi_label=False,
        )
        return format_prediction(result)
    except Exception:
        # Do not log the submitted message or expose stack traces to users.
        return "Classification unavailable. Please try again later.", {}


def build_demo():
    with gr.Blocks(title="TicketRoute", analytics_enabled=False, theme=gr.themes.Soft()) as demo:
        gr.Markdown(
            "# TicketRoute\n"
            "Route a customer support request to the right team using a CPU-based AI model.\n\n"
            "**Use anonymous, English-language examples only.** No messages are saved by this app."
        )
        message = gr.Textbox(
            label="Support message",
            lines=5,
            placeholder="Example: My subscription was charged twice this month.",
            max_lines=8,
            info=f"Maximum {MAX_CHARS} characters. Remove names, account details, and contact information.",
        )
        with gr.Row():
            submit = gr.Button("Classify request", variant="primary")
            clear = gr.Button("Clear")
        route = gr.Textbox(label="Recommended team", interactive=False)
        scores = gr.Label(label="Relative model scores", num_top_classes=len(LABELS))
        gr.Markdown("Scores are model estimates, not verified probabilities. Review uncertain requests manually.")
        submit.click(classify, inputs=message, outputs=[route, scores], api_name="classify")
        clear.click(lambda: ("", "", {}), inputs=[], outputs=[message, route, scores], api_name=False)
    return demo


if __name__ == "__main__":
    get_classifier()
    build_demo().queue(max_size=16, default_concurrency_limit=1).launch(
        server_name="0.0.0.0",
        server_port=int(os.environ.get("PORT", "7860")),
        share=False,
        show_error=False,
    )
