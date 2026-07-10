import sys
import os

sys.path.append(os.path.dirname(__file__))

import streamlit as st
from PIL import Image
import io
from detector import detect_disease


st.set_page_config(
    page_title="Skin Disease Detector",
    page_icon="🔬",
    layout="centered"
)

st.title("🔬 Skin Disease Detector")
st.caption(
    "Upload a photo of a skin condition to identify it and "
    "receive guidance on what to do next."
)

language = st.radio(
    "Select your preferred language for recommendations:",
    ["English", "Urdu"],
    horizontal=True
)

st.divider()

uploaded_file = st.file_uploader(
    "Upload a clear photo of the affected skin area",
    type=["jpg", "jpeg", "png"]
)

if uploaded_file is not None:
    image_bytes = uploaded_file.read()
    image = Image.open(io.BytesIO(image_bytes))

    col1, col2 = st.columns(2)
    with col1:
        st.subheader("Uploaded Image")
        st.image(image, use_container_width=True)

    with st.spinner("Analysing skin condition..."):
        result = detect_disease(image_bytes)

    with col2:
        st.subheader("Detection Result")

        if result["low_confidence"]:
            st.warning(
                "⚠️ Low confidence — please upload a clearer, "
                "well-lit photo of the affected area for better results."
            )
        else:
            st.success(f"**Condition Detected:** {result['disease']}")
            st.metric(
                label="Confidence Score",
                value=f"{result['confidence']}%"
            )

            if result["confidence"] >= 80:
                st.success("✅ High confidence detection")
            elif result["confidence"] >= 60:
                st.warning("⚠️ Moderate confidence — consider uploading a clearer photo")
            else:
                st.error("❌ Low confidence — please upload a clearer photo")

    if not result["low_confidence"]:
        st.divider()
        st.subheader("Top 5 Possible Conditions")
        for i, pred in enumerate(result["top5"]):
            st.write(
                f"{i+1}. **{pred['disease']}** — {pred['confidence']}%"
            )

        st.divider()
        st.info(
            "🔄 Treatment recommendations coming soon — "
            "integration with knowledge base in progress."
        )

        st.divider()
        st.caption(
            "⚠️ This tool is for informational purposes only and "
            "does not constitute medical advice. Please consult a "
            "qualified dermatologist for proper diagnosis and treatment."
        )