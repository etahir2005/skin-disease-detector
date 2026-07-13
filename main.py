"""
main.py — Streamlit web application for skin condition classification.

Entry point for the Skin Condition Classifier. Handles image upload,
validates file content, invokes the YOLOv8 classifier, displays results,
and fetches treatment recommendations from the n8n RAG pipeline.

Run:
    streamlit run main.py
"""

import logging

import filetype
import requests
import streamlit as st

from app.classifier import classify_skin_condition, load_image
from app.config import (
    HIGH_CONFIDENCE_THRESHOLD,
    MAX_UPLOAD_SIZE_MB,
    MODERATE_CONFIDENCE_THRESHOLD,
    N8N_TIMEOUT_SECONDS,
    N8N_WEBHOOK_URL,
    SUPPORTED_IMAGE_FORMATS,
    SUPPORTED_LANGUAGES,
    SUPPORTED_MIME_TYPES,
)

logger = logging.getLogger(__name__)

st.set_page_config(
    page_title="Skin Condition Classifier",
    page_icon="🔬",
    layout="centered",
)


# ── Rendering functions ───────────────────────────────────────────────────────


def render_header() -> None:
    """Render the application title and caption."""
    st.title("🔬 Skin Condition Classifier")
    st.caption(
        "Upload a photo of a skin condition to classify it and "
        "receive guidance on what to do next."
    )


def render_language_selector() -> str:
    """Render the language selection widget.

    Returns:
        The selected language string (e.g. 'English' or 'Urdu').
    """
    return st.radio(
        "Select your preferred language for recommendations:",
        SUPPORTED_LANGUAGES,
        horizontal=True,
    )


def render_image_upload() -> bytes | None:
    """Render the file uploader and validate the uploaded file.

    Validates both file size and actual file content (not just extension)
    using the filetype library to detect MIME type from magic bytes.

    Returns:
        Raw image bytes if a valid file was uploaded, otherwise None.
    """
    uploaded_file = st.file_uploader(
        "Upload a clear photo of the affected skin area",
        type=SUPPORTED_IMAGE_FORMATS,
    )

    if uploaded_file is None:
        return None

    image_bytes = uploaded_file.read()

    # Size check
    if len(image_bytes) > MAX_UPLOAD_SIZE_MB * 1024 * 1024:
        st.error(f"❌ File too large. Please upload an image under {MAX_UPLOAD_SIZE_MB} MB.")
        return None

    # Content check — validate actual bytes, not just the file extension
    kind = filetype.guess(image_bytes)
    if kind is None or kind.mime not in SUPPORTED_MIME_TYPES:
        st.error("❌ File is not a valid JPEG or PNG image.")
        return None

    return image_bytes


def render_classification_result(result: dict) -> None:
    """Render the top-1 classification result.

    Shows a low-confidence warning, a special Normal message, or the
    identified condition with a confidence badge — never contradictory
    states simultaneously.

    Args:
        result: Dict from classify_skin_condition() with keys:
            condition, confidence, is_low_confidence.
    """
    st.subheader("Classification Result")

    if result["is_low_confidence"]:
        st.warning(
            "⚠️ Could not confidently classify the condition. "
            "Please upload a clearer, well-lit photo of the affected area."
        )
        return

    condition = result["condition"]
    confidence = result["confidence"]

    if condition == "Normal":
        st.success("✅ No skin condition detected — your skin appears normal.")
    else:
        st.success(f"**Condition Identified:** {condition}")

    st.metric(label="Confidence Score", value=f"{confidence}%")

    high_pct = HIGH_CONFIDENCE_THRESHOLD * 100
    moderate_pct = MODERATE_CONFIDENCE_THRESHOLD * 100

    if confidence >= high_pct:
        st.success("✅ High confidence classification")
    elif confidence >= moderate_pct:
        st.warning("⚠️ Moderate confidence — consider uploading a clearer photo")


def render_top5(result: dict) -> None:
    """Render the top 5 predicted conditions.

    Args:
        result: Dict from classify_skin_condition() with key: top5.
    """
    st.divider()
    st.subheader("Top 5 Possible Conditions")
    for i, pred in enumerate(result["top5"]):
        st.write(f"{i + 1}. **{pred['condition']}** — {pred['confidence']}%")


def fetch_recommendation(condition: str, language: str) -> str | None:
    """Fetch a treatment recommendation from the n8n RAG webhook.

    POSTs the classified condition and preferred language to the n8n
    Skin Condition Recommendation workflow (Pinecone + Gemini). Returns
    None on any network or response failure so the UI degrades gracefully.

    Args:
        condition: Classified skin condition name (e.g. 'Acne').
        language: User's preferred language ('English' or 'Urdu').

    Returns:
        Recommendation text if the webhook responds successfully, else None.
    """
    try:
        response = requests.post(
            N8N_WEBHOOK_URL,
            json={"condition": condition, "language": language},
            timeout=N8N_TIMEOUT_SECONDS,
        )
        response.raise_for_status()
        return response.json().get("recommendation") or None
    except requests.exceptions.ConnectionError:
        return None  # n8n not running
    except requests.exceptions.Timeout:
        return None  # n8n took too long
    except Exception:
        logger.exception("Unexpected error fetching recommendation from n8n")
        return None


def render_recommendation(condition: str, language: str) -> None:
    """Render the treatment recommendation section.

    Calls fetch_recommendation() and displays the Gemini-generated text.
    Falls back to a placeholder message if n8n is unavailable.

    Args:
        condition: Classified skin condition name.
        language: User's preferred language ('English' or 'Urdu').
    """
    st.divider()
    st.subheader("Treatment Recommendation")

    with st.spinner("Fetching recommendation..."):
        recommendation = fetch_recommendation(condition, language)

    if recommendation:
        st.markdown(recommendation)
    else:
        st.info(
            "🔄 Could not reach the recommendation engine. "
            "Make sure n8n is running at localhost:5678."
        )


def render_disclaimer() -> None:
    """Render the medical disclaimer footer."""
    st.divider()
    st.caption(
        "⚠️ This tool is for informational purposes only and does not "
        "constitute medical advice. Please consult a qualified "
        "dermatologist for proper diagnosis and treatment."
    )


# ── Application entry point ───────────────────────────────────────────────────


def main() -> None:
    """Orchestrate the full Streamlit application flow.

    1. Render header and language selector.
    2. Accept and validate the image upload.
    3. Decode the image once — shared between display and classifier.
    4. Run classification and render results side-by-side.
    5. Show top 5 and fetch recommendation from n8n for actionable results.
    6. Render the medical disclaimer.
    """
    render_header()
    language = render_language_selector()

    st.divider()

    image_bytes = render_image_upload()
    if image_bytes is None:
        return

    # Decode once — PIL Image used for both st.image display and inference.
    try:
        image = load_image(image_bytes)
    except ValueError as exc:
        st.error(f"❌ {exc}")
        return

    col1, col2 = st.columns(2)

    with col1:
        st.subheader("Uploaded Image")
        st.image(image, use_container_width=True)

    with col2:
        with st.spinner("Classifying skin condition..."):
            try:
                result = classify_skin_condition(image)
            except FileNotFoundError:
                st.error(
                    "❌ Model weights not found. "
                    "See model/README.md for download instructions."
                )
                st.stop()
            except RuntimeError:
                st.error("❌ Classification failed. Please try a different image.")
                st.stop()

        render_classification_result(result)

    if not result["is_low_confidence"] and result["condition"] != "Normal":
        render_top5(result)
        render_recommendation(result["condition"], language)

    render_disclaimer()


if __name__ == "__main__":
    main()
