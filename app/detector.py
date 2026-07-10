import sys
import os

sys.path.append(os.path.dirname(__file__))

from ultralytics import YOLO
from PIL import Image
import io


MODEL_PATH = os.path.join(
    os.path.dirname(__file__), "..", "model", "best.pt"
)

model = YOLO(MODEL_PATH)


def detect_disease(image_bytes: bytes) -> dict:
    """
    Takes image bytes from Streamlit uploader.
    Returns disease class, confidence score and annotated image.
    """
    image = Image.open(io.BytesIO(image_bytes))

    results = model(image)

    top1_index = results[0].probs.top1
    top1_conf = float(results[0].probs.top1conf)
    class_name = results[0].names[top1_index]

    top5_indices = results[0].probs.top5
    top5_confs = results[0].probs.top5conf.tolist()
    top5 = [
        {
            "disease": results[0].names[idx],
            "confidence": round(float(conf) * 100, 2)
        }
        for idx, conf in zip(top5_indices, top5_confs)
    ]

    return {
        "disease": class_name,
        "confidence": round(top1_conf * 100, 2),
        "top5": top5,
        "low_confidence": top1_conf < 0.4
    }