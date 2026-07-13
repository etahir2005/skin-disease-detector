# 🔬 Skin Condition Classifier

A computer vision web app that classifies 24 skin conditions from photographs
using a fine-tuned YOLOv8 model, with AI-powered treatment recommendations via
a RAG pipeline built in n8n. Designed for users in Pakistan with limited access
to dermatologists.

---

## Features

- Classifies 24 skin conditions including acne, melanoma, psoriasis, and eczema
- Confidence scoring with high / moderate / low thresholds
- Top 5 alternative condition predictions
- English, Urdu, and Roman Urdu treatment recommendations via n8n RAG pipeline
- Clean Streamlit web interface

---

## Tech Stack

| Layer | Technology |
|---|---|
| Classification model | YOLOv8s (Ultralytics) |
| Web interface | Streamlit |
| Recommendation workflow | n8n (self-hosted) |
| Vector database | Pinecone (768-dim, cosine, AWS us-east-1) |
| Embedding model | BAAI/bge-base-en-v1.5 (Hugging Face Inference API) |
| LLM | Google Gemini 1.5 Flash |
| Knowledge base | DermNet NZ (25 articles, 609 vectors) |

---

## Dataset

| Property | Value |
|---|---|
| Name | Skin Diseases Cancer Comprehensive Dataset |
| Source | Kaggle — anieetorudofia |
| Classes | 24 |
| Total images | ~13,358 |
| Train split | 80% — 10,676 images |
| Validation split | 20% — 2,682 images |
| Split method | sklearn train_test_split, random_state=42 |

---

## Installation

### 1. Clone and set up

```bash
git clone https://github.com/etahir2005/skin-disease-detector.git
cd skin-disease-detector

python -m venv venv

# Windows
venv\Scripts\activate

# macOS / Linux
source venv/bin/activate

pip install -r requirements.txt
pip install -e .
```

### 2. Configure environment variables

```bash
cp .env.example .env
# Open .env and fill in your Gemini and Pinecone API keys
```

### 3. Download model weights

Model weights are not included in the repository.
See [model/README.md](model/README.md) for instructions.
Place the file at: `model/weights/best.pt`

### 4. Set up n8n (for treatment recommendations)

```bash
npm install -g n8n
n8n start
```

Import both workflows from the `n8n/` folder.
See [n8n/README.md](n8n/README.md) for full setup instructions.

---

## Running the App

```bash
streamlit run main.py
```

Open [http://localhost:8501](http://localhost:8501)

---

## Running Tests

```bash
pytest tests/ -v
```

## Running the Linter

```bash
ruff check .
```

---

## Project Structure

```
skin-disease-detector/
├── .github/
│   ├── workflows/ci.yml          # Lint + test on every push and PR
│   └── PULL_REQUEST_TEMPLATE.md
├── .streamlit/
│   └── config.toml               # Upload limit, analytics, theme
├── app/
│   ├── __init__.py
│   ├── classifier.py             # YOLOv8 inference — load, infer, parse
│   └── config.py                 # All constants and environment config
├── model/
│   ├── README.md                 # Download instructions
│   └── weights/
│       └── best.pt               # Gitignored — download separately
├── n8n/
│   ├── README.md
│   ├── skin-condition-ingestion.json
│   └── skin-condition-recommendation.json
├── notebooks/
│   └── skin_condition_training.ipynb
├── tests/
│   ├── conftest.py               # Shared fixtures
│   ├── test_classifier.py
│   └── test_config.py
├── .env.example
├── .gitattributes
├── .gitignore
├── main.py                       # Streamlit entry point
├── pyproject.toml
├── README.md
└── requirements.txt
```

---

## Model Performance

| Metric | Score |
|---|---|
| Top-1 Accuracy | 73.9% |
| Top-5 Accuracy | 94.2% |
| Architecture | YOLOv8s (classification) |
| Training epochs | 20 (patience = 5) |
| Training time | ~21 min on Tesla T4 |

---

## Disclaimer

This tool is for informational purposes only and does not constitute medical
advice. Always consult a qualified dermatologist for proper diagnosis and
treatment.