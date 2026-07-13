"""
classifier.py — Skin condition classification using YOLOv8.

Loads a fine-tuned YOLOv8 classification model and exposes a single
public function `classify_skin_condition` for use by the Streamlit UI.

Each function has exactly one responsibility:
    get_model()                     — lazy model loading with Streamlit caching
    load_image(image_bytes)         — decode bytes into a PIL Image
    run_inference(image)            — run YOLOv8 inference on a PIL Image
    parse_results(results)          — structure raw YOLO output into a dict
    classify_skin_condition(image)  — public API, orchestrates the above

Note: YOLO resizes images to 224×224 internally at inference time,
matching imgsz=224 used during training. No manual resize is needed.
"""

import io
import os

import streamlit as st
from PIL import Image, UnidentifiedImageError
from ultralytics import YOLO

from app.config import LOW_CONFIDENCE_THRESHOLD, MODEL_PATH

# ── Model loading ─────────────────────────────────────────────────────────────


@st.cache_resource
def get_model() -> YOLO:
    """Load and cache the YOLOv8 classification model.

    Uses Streamlit's cache_resource decorator so the model is loaded
    exactly once per server process, regardless of how many times the
    Streamlit script reruns or how many users are connected.

    Returns:
        A loaded YOLO model instance ready for inference.

    Raises:
        FileNotFoundError: If best.pt is not found at MODEL_PATH.
            Download it from the Kaggle training notebook and place it
            at model/weights/best.pt. See model/README.md.
    """
    if not os.path.exists(MODEL_PATH):
        raise FileNotFoundError(
            f"Model weights not found at '{MODEL_PATH}'. "
            "Download best.pt from the Kaggle notebook output and place "
            "it at model/weights/best.pt. See model/README.md."
        )
    return YOLO(str(MODEL_PATH))


# ── Image loading ─────────────────────────────────────────────────────────────


def load_image(image_bytes: bytes) -> Image.Image:
    """Decode raw image bytes into a PIL Image.

    Args:
        image_bytes: Raw bytes from the Streamlit file uploader.

    Returns:
        A PIL Image object.

    Raises:
        ValueError: If the bytes cannot be decoded as a valid image.
    """
    try:
        return Image.open(io.BytesIO(image_bytes))
    except UnidentifiedImageError as exc:
        raise ValueError(
            "The uploaded file is not a valid image. "
            "Please upload a JPEG or PNG file."
        ) from exc
    except OSError as exc:
        raise ValueError(f"Could not read image data: {exc}") from exc


# ── Inference ─────────────────────────────────────────────────────────────────


def run_inference(image: Image.Image) -> list:
    """Run YOLOv8 classification inference on a PIL Image.

    Args:
        image: A PIL Image to classify.

    Returns:
        Raw YOLO results list.

    Raises:
        FileNotFoundError: If model weights are missing.
        RuntimeError: If inference fails for any other reason.
    """
    try:
        model = get_model()
        return model(image, verbose=False)
    except FileNotFoundError:
        raise
    except Exception as exc:
        raise RuntimeError(f"Model inference failed: {exc}") from exc


# ── Result parsing ────────────────────────────────────────────────────────────


def parse_results(results: list) -> dict:
    """Parse raw YOLO classification output into a structured dictionary.

    Args:
        results: Raw output list from run_inference().

    Returns:
        A dictionary with the following keys:

        condition (str):
            Top predicted skin condition name.
        confidence (float):
            Top-1 confidence as a percentage (0.00 – 100.00).
        top5 (list[dict]):
            Top 5 predictions, each with keys:
                - ``condition`` (str)
                - ``confidence`` (float, percentage)
        is_low_confidence (bool):
            True when confidence < LOW_CONFIDENCE_THRESHOLD (0.40).

    Raises:
        RuntimeError: If the model output is missing or malformed.
            This usually means best.pt is a detection model, not
            a classification model (task=classify).
    """
    if not results or results[0].probs is None:
        raise RuntimeError(
            "Model returned no classification output. "
            "Verify that best.pt is a YOLOv8 classification model "
            "(task=classify), not a detection model."
        )

    result = results[0]
    top1_index = result.probs.top1
    top1_conf = float(result.probs.top1conf)
    condition = result.names[top1_index]

    top5 = [
        {
            "condition": result.names[idx],
            "confidence": round(float(conf) * 100, 2),
        }
        for idx, conf in zip(
            result.probs.top5,
            result.probs.top5conf.tolist(),
        )
    ]

    return {
        "condition": condition,
        "confidence": round(top1_conf * 100, 2),
        "top5": top5,
        "is_low_confidence": top1_conf < LOW_CONFIDENCE_THRESHOLD,
    }


# ── Public API ────────────────────────────────────────────────────────────────


def classify_skin_condition(image: Image.Image) -> dict:
    """Classify the skin condition visible in a PIL Image.

    This is the only function main.py should call directly.
    It orchestrates run_inference → parse_results.

    Args:
        image: A PIL Image (any size; YOLO resizes to 224×224 internally).

    Returns:
        Dict with keys: condition, confidence, top5, is_low_confidence.
        See parse_results() for the full schema.

    Raises:
        FileNotFoundError: If model weights are not installed.
        RuntimeError: If inference or result parsing fails.
    """
    results = run_inference(image)
    return parse_results(results)
