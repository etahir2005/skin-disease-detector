"""
main.py — Streamlit web application for skin condition classification.

Entry point for the Skin Condition Classifier. Handles image upload,
validates file content, invokes the YOLOv8 classifier, and displays
results with a placeholder for treatment recommendations.

Treatment recommendations are wired to the n8n RAG pipeline in the
feature/n8n-integration branch.

Run:
    streamlit run main.py
"""

import filetype
import streamlit as st

from app.classifier import classify_skin_condition, load_image
from app.config import (
    HIGH_CONFIDENCE_THRESHOLD,
    MAX_UPLOAD_SIZE_MB,
    MODERATE_CONFIDENCE_THRESHOLD,
    SUPPORTED_IMAGE_FORMATS,
    SUPPORTED_LANGUAGES,
    SUPPORTED_MIME_TYPES,
)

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


def render_recommendation() -> None:
    """Render the treatment recommendation placeholder.

    The full implementation (Pinecone + Gemini via n8n webhook) is
    added in the feature/n8n-integration branch.
    """
    st.divider()
    st.subheader("Treatment Recommendation")
    st.info(
        "🔄 Treatment recommendations coming soon — "
        "integration with knowledge base in progress."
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
    3. Decode the image once — the PIL Image is shared between the
       display column and the classifier (no double decode).
    4. Run classification and render results side-by-side.
    5. Show top 5 and recommendation for non-normal, confident results.
    6. Render the medical disclaimer.
    """
    render_header()
    language = render_language_selector()  # noqa: F841 — used in n8n branch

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
        render_recommendation()

    render_disclaimer()


if __name__ == "__main__":
    main()
