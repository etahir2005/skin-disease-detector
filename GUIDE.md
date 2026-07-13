# Skin Condition Classifier — Complete Implementation Guide

**Start → Finished. Every file. Every command.**

---

## Final Project Structure

```
skin-disease-detector/
├── .github/
│   ├── workflows/
│   │   └── ci.yml
│   └── PULL_REQUEST_TEMPLATE.md
├── .streamlit/
│   └── config.toml
├── app/
│   ├── __init__.py
│   ├── classifier.py
│   └── config.py
├── model/
│   ├── README.md
│   └── weights/
│       └── .gitkeep          ← best.pt lives here, gitignored
├── n8n/
│   ├── README.md
│   ├── skin-condition-ingestion.json
│   └── skin-condition-recommendation.json
├── notebooks/
│   └── skin_condition_training.ipynb
├── tests/
│   ├── __init__.py
│   ├── conftest.py
│   ├── test_classifier.py
│   └── test_config.py
├── .env                      ← gitignored, your real keys
├── .env.example
├── .gitattributes
├── .gitignore
├── main.py                   ← at root, not inside app/
├── pyproject.toml
├── README.md
└── requirements.txt
```

---

## Two Branches

| Branch | Purpose | Base |
|---|---|---|
| `refactor/code-review-fixes` | All refactoring — zero new features | `development` |
| `feature/n8n-integration` | n8n connection + workflow exports | `refactor/code-review-fixes` |

---

## PART A — Complete the n8n Workflow (do this before any code)

Open a terminal and start n8n. Keep it running throughout.

```powershell
n8n start
```

Open `http://localhost:5678` → open the **Skin Disease Recommendation** workflow.

---

### Node 1 — Fix the Webhook (already exists)

Click the Webhook node → Edit:
- **HTTP Method:** POST
- **Path:** `skin-recommend`
- **Respond:** `Using Respond to Webhook Node`

Save.

---

### Node 2 — Pinecone Vector Store

Click **+** after Webhook → search `Pinecone Vector Store` → add it.

Settings:
- **Operation:** Get Ranked Documents
- **Pinecone Credential:** your saved credential
- **Index:** `skin-disease`
- **Query:** click `{}` expression → `{{ $json.body.condition }}`
- **Top K:** `5`

Click **Add Embeddings** → **Hugging Face Inference API**:
- **Model:** `BAAI/bge-base-en-v1.5`

Save.

---

### Node 3 — Code Node

Click **+** → search `Code` → add it.

- **Language:** JavaScript
- **Mode:** Run Once for All Items

```javascript
const items = $input.all();

const context = items
  .map(item =>
    item.json.pageContent ||
    item.json.text ||
    item.json.document ||
    ''
  )
  .filter(t => t.length > 10)
  .join('\n\n---\n\n');

const condition = $('Webhook').first().json.body.condition;
const language  = $('Webhook').first().json.body.language || 'English';

return [{ json: { context, condition, language } }];
```

Save.

---

### Node 4 — Basic LLM Chain

Click **+** → search `Basic LLM Chain` → add it.

**Prompt:**

```
You are a helpful medical information assistant for users in Pakistan
with limited access to dermatologists.

A skin condition classifier identified: {{ $json.condition }}

Relevant medical information from DermNet NZ:
{{ $json.context }}

Write a treatment recommendation for {{ $json.condition }} in {{ $json.language }}.

Rules:
- Use plain, simple language
- Structure as three sections:
  1. What is this? (1-2 sentences)
  2. What can you do? (3-4 bullet points)
  3. When to see a doctor? (1-2 sentences)
- Under 200 words total
- Remind the user this is not a diagnosis
- If condition is Normal, reassure the user their skin looks healthy
```

Click **Add Chat Model** → **Google Gemini Chat Model**:
- **Model:** `gemini-1.5-flash`

Save.

---

### Node 5 — Respond to Webhook

Click **+** → search `Respond to Webhook` → add it.

- **Respond With:** JSON
- **Response Body:** click `{}` → paste:

```json
{ "recommendation": "{{ $json.text }}" }
```

Save.

---

### Activate and Test

Chain must be:
```
Webhook → Pinecone Vector Store → Code → Basic LLM Chain → Respond to Webhook
```

Toggle **Activate** (top-right).

Test in a new PowerShell window:

```powershell
$body = '{"condition":"Acne","language":"English"}'
Invoke-WebRequest `
  -Uri "http://localhost:5678/webhook/skin-recommend" `
  -Method POST `
  -ContentType "application/json" `
  -Body $body | Select-Object -ExpandProperty Content
```

Expected: `{"recommendation":"Acne is a common skin condition..."}`

Test Urdu:

```powershell
$body = '{"condition":"Acne","language":"Urdu"}'
Invoke-WebRequest `
  -Uri "http://localhost:5678/webhook/skin-recommend" `
  -Method POST `
  -ContentType "application/json" `
  -Body $body | Select-Object -ExpandProperty Content
```

Both work → n8n done. Move to PART B.

Test Roman Urdu:

```powershell
$body = '{"condition":"Acne","language":"Roman Urdu"}'
Invoke-WebRequest `
  -Uri "http://localhost:5678/webhook/skin-recommend" `
  -Method POST `
  -ContentType "application/json" `
  -Body $body -UseBasicParsing | Select-Object -ExpandProperty Content
```

Expected: recommendation in Roman Urdu (Latin alphabet, e.g. "Acne tab hote hain jab...").

All three languages confirmed → n8n done. Move to PART B.

---

### Export Workflows

In n8n for **each** workflow:

1. Open it → click `⋯` (top-right) → **Download**
2. Save as:
   - `skin-condition-ingestion.json`
   - `skin-condition-recommendation.json`

You will add these to the repo in PART C.

---

## PART B — Branch 1: `refactor/code-review-fixes`

Open project terminal with venv activated:

```powershell
cd C:\Users\eesha\Downloads\skin-disease-detector
venv\Scripts\activate
```

> **If you already have a `refactor/code-review-fixes` branch on GitHub** from a previous session, close that PR and delete the branch on GitHub. We are starting clean so this guide is the single source of truth.

```powershell
git checkout development
git pull origin development
git checkout -b refactor/code-review-fixes
git branch
# * refactor/code-review-fixes
```

---

### Step B-1 — `.gitattributes`

Create `.gitattributes` at project root:

```
* text=auto eol=lf

*.py           text eol=lf
*.ipynb        text eol=lf
*.toml         text eol=lf
*.md           text eol=lf
*.txt          text eol=lf
*.json         text eol=lf
*.yml          text eol=lf
*.yaml         text eol=lf
*.env.example  text eol=lf

.gitignore     text eol=lf
.gitattributes text eol=lf

*.bat text eol=crlf
*.cmd text eol=crlf
```

```powershell
git add .gitattributes
git add --renormalize .
git commit -m "chore: add .gitattributes and normalize line endings to LF"
```

---

### Step B-2 — `.gitignore`

Replace the **entire** contents of `.gitignore`:

```gitignore
# Virtual environment
venv/
.venv/

# Environment variables — never commit real keys
.env

# Python cache
**/__pycache__/
*.pyc
*.pyo
*.pyd

# Build and distribution
*.egg-info/
dist/
build/

# Testing and coverage
.pytest_cache/
.coverage
htmlcov/

# Type checking and linting
.mypy_cache/
.ruff_cache/

# IDE
.idea/
.vscode/

# OS
.DS_Store
Thumbs.db

# Model weights — download separately, see model/README.md
model/weights/best.pt

# Jupyter checkpoints
.ipynb_checkpoints/

# Streamlit
.streamlit/secrets.toml
```

```powershell
git add .gitignore
git commit -m "chore: update .gitignore with complete exclusion patterns"
```

---

### Step B-3 — Remove `scripts/` and `app/__pycache__`

```powershell
git rm -r --cached scripts 2>$null
Remove-Item -Recurse -Force scripts -ErrorAction SilentlyContinue

git rm -r --cached app/__pycache__ 2>$null
Remove-Item -Recurse -Force app\__pycache__ -ErrorAction SilentlyContinue
```

```powershell
git add -A
git commit -m "chore: remove empty scripts/ directory and cached pycache"
```

---

### Step B-4 — `pyproject.toml`

Create `pyproject.toml` at project root:

```toml
[build-system]
requires = ["setuptools>=68.0"]
build-backend = "setuptools.backends.legacy:build"

[project]
name = "skin-condition-classifier"
version = "0.1.0"
description = "Skin condition classifier using YOLOv8 and Streamlit"
requires-python = ">=3.10"
dependencies = [
    "streamlit>=1.35.0",
    "ultralytics>=8.0.0",
    "Pillow>=10.0.0",
    "python-dotenv>=1.0.0",
    "requests>=2.31.0",
    "filetype>=1.2.0",
]

[tool.setuptools.packages.find]
where = ["."]
include = ["app*"]

[tool.pytest.ini_options]
testpaths = ["tests"]
python_files = ["test_*.py"]
python_classes = ["Test*"]
python_functions = ["test_*"]

[tool.ruff]
line-length = 100
target-version = "py310"

[tool.ruff.lint]
select = ["E", "F", "W", "I"]
```

```powershell
git add pyproject.toml
git commit -m "chore: add pyproject.toml with project metadata, pytest, and ruff config"
```

---

### Step B-5 — `requirements.txt`

Create `requirements.txt`:

```
# Python 3.10+ required
# Install: pip install -r requirements.txt && pip install -e .

streamlit>=1.35.0
ultralytics>=8.0.0
Pillow>=10.0.0
python-dotenv>=1.0.0
requests>=2.31.0
filetype>=1.2.0

# Development
pytest>=8.0.0
ruff>=0.4.0
```

```powershell
git add requirements.txt
git commit -m "chore: add requirements.txt with all direct and dev dependencies"
```

Install everything:

```powershell
pip install -r requirements.txt
pip install -e .
```

Verify:

```powershell
python -c "import app; print('Package OK')"
ruff --version
pytest --version
```

---

### Step B-6 — `.env.example`

Create `.env.example`:

```bash
# Copy this file to .env and fill in your values.
# .env is gitignored and will never be committed.

# Google Gemini API key — used by the n8n recommendation workflow
GEMINI_API_KEY=your_gemini_api_key_here

# Pinecone API key — used by n8n for vector retrieval
PINECONE_API_KEY=your_pinecone_api_key_here

# n8n webhook URL — update if n8n runs on a different host or port
N8N_WEBHOOK_URL=http://localhost:5678/webhook/skin-recommend

# Model weights path — relative to project root
MODEL_PATH=model/weights/best.pt
```

```powershell
git add .env.example
git commit -m "chore: add .env.example documenting all required environment variables"
```

---

### Step B-7 — GitHub Actions CI

Create `.github\workflows\ci.yml` (create the folders first):

```powershell
mkdir .github\workflows -Force
```

File `.github\workflows\ci.yml`:

```yaml
name: CI

on:
  push:
    branches:
      - main
      - development
      - "refactor/**"
      - "feature/**"
      - "fix/**"
      - "chore/**"
      - "docs/**"
  pull_request:
    branches:
      - main
      - development

jobs:
  lint:
    name: Lint (ruff)
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4

      - name: Set up Python
        uses: actions/setup-python@v5
        with:
          python-version: "3.10"

      - name: Install ruff
        run: pip install "ruff>=0.4.0"

      - name: Run ruff
        run: ruff check .

  test:
    name: Test (pytest)
    runs-on: ubuntu-latest
    needs: lint
    steps:
      - uses: actions/checkout@v4

      - name: Set up Python
        uses: actions/setup-python@v5
        with:
          python-version: "3.10"

      - name: Install dependencies
        run: |
          pip install -r requirements.txt
          pip install -e .

      - name: Run tests
        env:
          MODEL_PATH: model/weights/best.pt
        run: pytest tests/ -v
```

```powershell
git add .github\
git commit -m "ci: add GitHub Actions workflow — lint with ruff, test with pytest"
```

---

### Step B-8 — PR Template

Create `.github\PULL_REQUEST_TEMPLATE.md`:

```markdown
## What does this PR do?

<!-- One paragraph describing the change and why it was made. -->

## Type of change

- [ ] Refactor (no new functionality)
- [ ] Feature (new functionality)
- [ ] Bug fix
- [ ] Documentation
- [ ] CI / tooling

## How to test

<!-- Steps to verify this works. -->

## Checklist

- [ ] `pytest tests/ -v` passes
- [ ] `ruff check .` passes
- [ ] No secrets or API keys in code
- [ ] Docstrings updated for changed functions
- [ ] `README.md` updated if usage changed
```

```powershell
git add .github\PULL_REQUEST_TEMPLATE.md
git commit -m "chore: add PR template with checklist"
```

---

### Step B-9 — `.streamlit/config.toml`

```powershell
mkdir .streamlit -Force
```

Create `.streamlit\config.toml`:

```toml
[server]
maxUploadSize = 10

[browser]
gatherUsageStats = false

[theme]
base = "dark"
```

```powershell
git add .streamlit\
git commit -m "chore: add Streamlit server config — 10MB upload limit, disable analytics"
```

---

### Step B-10 — `app/__init__.py`

Create `app\__init__.py`:

```python
"""
app — Skin Condition Classifier application package.

Public API:
    classifier.classify_skin_condition  — classify a PIL Image
    classifier.load_image               — decode bytes to PIL Image
    config.*                            — all constants and env config
"""
```

```powershell
git add app\__init__.py
git commit -m "chore: add app/__init__.py — make app a proper Python package"
```

---

### Step B-11 — `app/config.py`

Create `app\config.py`:

```python
"""
config.py — Centralized application configuration.

All constants, thresholds, file paths, and environment variables live
here. Import from this module; never hardcode values in classifier.py
or main.py.

Usage:
    from app.config import LOW_CONFIDENCE_THRESHOLD, MODEL_PATH

Setup:
    Copy .env.example to .env and fill in your API keys.
"""

import os
from pathlib import Path

from dotenv import load_dotenv

# Load .env into os.environ — safe to call multiple times.
load_dotenv()

# ── Paths ─────────────────────────────────────────────────────────────────────

PROJECT_ROOT = Path(__file__).parent.parent
MODEL_PATH = PROJECT_ROOT / os.getenv("MODEL_PATH", "model/weights/best.pt")

# ── Classification confidence thresholds ──────────────────────────────────────

# Below this value the image quality is considered insufficient.
LOW_CONFIDENCE_THRESHOLD = 0.40

# Above this value the classification is considered high-confidence.
HIGH_CONFIDENCE_THRESHOLD = 0.80

# Above this value the classification is considered moderate-confidence.
MODERATE_CONFIDENCE_THRESHOLD = 0.60

# ── File upload ───────────────────────────────────────────────────────────────

SUPPORTED_IMAGE_FORMATS = ["jpg", "jpeg", "png"]
SUPPORTED_MIME_TYPES = ["image/jpeg", "image/png"]
MAX_UPLOAD_SIZE_MB = 10

# ── Language ──────────────────────────────────────────────────────────────────

SUPPORTED_LANGUAGES = ["English", "Urdu", "Roman Urdu"]

# ── n8n integration ───────────────────────────────────────────────────────────

N8N_WEBHOOK_URL = os.getenv(
    "N8N_WEBHOOK_URL",
    "http://localhost:5678/webhook/skin-recommend",
)
N8N_TIMEOUT_SECONDS = 30

# ── External API keys (loaded from .env) ──────────────────────────────────────

GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
PINECONE_API_KEY = os.getenv("PINECONE_API_KEY")
```

```powershell
git add app\config.py
git commit -m "feat: add config.py — centralize all constants and environment variables"
```

Verify:

```powershell
python -c "from app.config import LOW_CONFIDENCE_THRESHOLD, MODEL_PATH; print(LOW_CONFIDENCE_THRESHOLD, MODEL_PATH)"
# 0.4 .../model/weights/best.pt
```

---

### Step B-12 — `app/classifier.py`

Delete `app\detector.py` and create `app\classifier.py`:

```python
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
```

```powershell
git rm app\detector.py
git add app\classifier.py
git commit -m "refactor: replace detector.py with classifier.py

- Rename file: detector.py -> classifier.py
- Rename function: detect_disease -> classify_skin_condition
- Split into single-responsibility functions:
  get_model, load_image, run_inference, parse_results, classify_skin_condition
- Add @st.cache_resource — model loads once per server process
- Add FileNotFoundError guard with clear download instructions
- Fix stale docstring: removed 'annotated image' (never returned)
- Rename dict keys: disease->condition, low_confidence->is_low_confidence
- Remove sys.path.append — proper package via pyproject.toml
- Replace magic number 0.4 with LOW_CONFIDENCE_THRESHOLD from config
- Add specific exception handling: UnidentifiedImageError, OSError, RuntimeError
- Add Google-style docstrings to all functions"
```

Verify:

```powershell
python -c "from app.classifier import classify_skin_condition, load_image, parse_results; print('OK')"
```

---

### Step B-13 — Move `model/best.pt`

```powershell
mkdir model\weights -Force
Move-Item model\best.pt model\weights\best.pt
New-Item -ItemType File model\weights\.gitkeep -Force
git add model\weights\.gitkeep
git commit -m "chore: move best.pt to model/weights/ — update directory structure"
```

---

### Step B-14 — `model/README.md`

Create `model\README.md`:

```markdown
# Model Weights

`best.pt` is **not included** in this repository (gitignored — binary
files must not be version controlled).

## Download Instructions

1. Open `notebooks/skin_condition_training.ipynb` on Kaggle
2. Run all cells (Tesla T4 GPU, ~21 minutes)
3. Download `/kaggle/working/skin_condition_model/weights/best.pt`
4. Place it at `model/weights/best.pt`

## Model Details

| Property | Value |
|---|---|
| Architecture | YOLOv8s (classification) |
| Input size | 224 × 224 (YOLO handles resize internally) |
| Classes | 24 |
| Top-1 Accuracy | 73.9% |
| Top-5 Accuracy | 94.2% |
| Epochs | 20 (patience = 5) |
| Hardware | Tesla T4 (Kaggle free tier) |
| Training time | ~21 minutes |
| File size | ~10.3 MB |

## 24 Classes

Acne, Actinic Keratosis, Basal Cell Carcinoma, Benign Tumors, Bullous,
Candidiasis, Drug Eruption, Eczema, Infestations & Bites, Lichen, Lupus,
Melanoma, Moles, Normal, Psoriasis, Rosacea, Seborrheic Keratoses,
Squamous Cell Carcinoma, Sun/Sunlight Damage, Tinea, Vascular Tumors,
Vasculitis, Vitiligo, Warts
```

```powershell
git add model\README.md
git commit -m "docs: add model/README.md with download instructions and model details"
```

---

### Step B-15 — `notebooks/`

```powershell
mkdir notebooks -Force
```

Copy your notebook:

```powershell
Copy-Item "C:\Users\eesha\Downloads\notebook3cda2e39d0.ipynb" "notebooks\skin_condition_training.ipynb"
```

Open the notebook in VS Code and make these edits:

**Cell 0** — keep only the os.walk loop:

```python
import os

for dirname, _, filenames in os.walk('/kaggle/input'):
    for filename in filenames:
        print(os.path.join(dirname, filename))
```

**Cell 1** — remove unused imports (numpy, pandas, kagglehub), fix comment spacing:

```python
# Install dependencies
!pip install ultralytics scikit-learn -q

# Check GPU availability
from ultralytics import YOLO
import torch
print("GPU available:", torch.cuda.is_available())

import os
dataset_path = "/kaggle/input"
print(os.listdir(dataset_path))
```

**Delete the duplicate GPU check cell** (the one that repeats `torch.cuda.is_available()`).

**Split the combined cell** into two separate cells:

Cell — Dataset splitting:

```python
import os
import shutil
from sklearn.model_selection import train_test_split

DATASET_PATH = (
    "/kaggle/input/datasets/anieetorudofia/"
    "skin-diseases-cancer-comprehensive-dataset/"
    "NOMA_AI_COMPREHENSIVE DATASET"
)
OUTPUT_PATH = "/kaggle/working/skin_dataset"

print("Splitting dataset...")
classes = os.listdir(DATASET_PATH)
print(f"Found {len(classes)} classes")

for class_name in classes:
    class_path = os.path.join(DATASET_PATH, class_name)
    if not os.path.isdir(class_path):
        continue
    images = [
        f for f in os.listdir(class_path)
        if f.lower().endswith(('.jpg', '.jpeg', '.png'))
    ]
    if len(images) < 2:
        print(f"Skipping {class_name} — not enough images")
        continue
    train_imgs, val_imgs = train_test_split(
        images, test_size=0.2, random_state=42
    )
    for split, split_imgs in [("train", train_imgs), ("val", val_imgs)]:
        split_dir = os.path.join(OUTPUT_PATH, split, class_name)
        os.makedirs(split_dir, exist_ok=True)
        for img in split_imgs:
            shutil.copy(os.path.join(class_path, img), os.path.join(split_dir, img))

print("Split complete")
```

Cell — Model training:

```python
from ultralytics import YOLO

print("Starting training...")

model = YOLO("yolov8s-cls.pt")

results = model.train(
    data=OUTPUT_PATH,
    epochs=20,
    imgsz=224,
    batch=32,
    device=0,
    project="/kaggle/working",
    name="skin_condition_model",
    patience=5,
    workers=2,
)

print("Training complete!")
print("Best model: /kaggle/working/skin_condition_model/weights/best.pt")
```

```powershell
git add notebooks\
git commit -m "docs: add training notebook with code quality fixes

- Rename: hash filename -> skin_condition_training.ipynb
- Remove unused imports: numpy, pandas, kagglehub
- Remove duplicate GPU check cell
- Remove unused pathlib import
- Split combined cell: dataset splitting + model training separated
- Fix all comment spacing: #Comment -> # Comment"
```

---

### Step B-16 — `tests/`

```powershell
mkdir tests -Force
New-Item -ItemType File tests\__init__.py -Force
```

**`tests\conftest.py`:**

```python
"""
conftest.py — Shared pytest fixtures for the skin condition classifier test suite.

pytest discovers this file automatically and makes fixtures defined here
available to all test modules without explicit imports.
"""

import io

import pytest
from PIL import Image


@pytest.fixture
def sample_image() -> Image.Image:
    """Return a minimal 224x224 RGB PIL Image for testing."""
    return Image.new("RGB", (224, 224), color=(200, 150, 100))


@pytest.fixture
def sample_image_bytes() -> bytes:
    """Return valid JPEG bytes of a 224x224 RGB image for testing."""
    img = Image.new("RGB", (224, 224), color=(200, 150, 100))
    buf = io.BytesIO()
    img.save(buf, format="JPEG")
    return buf.getvalue()
```

---

**`tests\test_classifier.py`:**

```python
"""
test_classifier.py — Unit tests for app/classifier.py.

All tests mock the YOLO model so no model weights are required to run.
"""

from unittest.mock import MagicMock, patch

import pytest
from PIL import Image

from app.config import LOW_CONFIDENCE_THRESHOLD


# ── Test helpers ──────────────────────────────────────────────────────────────


def _mock_results(condition: str, conf: float) -> list:
    """Build a minimal mock YOLO results list."""
    m = MagicMock()
    m.probs.top1 = 0
    m.probs.top1conf = conf
    m.names = {0: condition, 1: "Eczema", 2: "Psoriasis", 3: "Rosacea", 4: "Vitiligo"}
    m.probs.top5 = [0, 1, 2, 3, 4]
    m.probs.top5conf.tolist.return_value = [conf, 0.05, 0.03, 0.02, 0.01]
    return [m]


# ── parse_results ─────────────────────────────────────────────────────────────


class TestParseResults:
    def test_returns_correct_condition(self):
        from app.classifier import parse_results

        assert parse_results(_mock_results("Acne", 0.99))["condition"] == "Acne"

    def test_confidence_is_percentage(self):
        from app.classifier import parse_results

        assert parse_results(_mock_results("Acne", 0.99))["confidence"] == 99.0

    def test_is_low_confidence_false_above_threshold(self):
        from app.classifier import parse_results

        result = parse_results(_mock_results("Acne", LOW_CONFIDENCE_THRESHOLD + 0.01))
        assert result["is_low_confidence"] is False

    def test_is_low_confidence_true_below_threshold(self):
        from app.classifier import parse_results

        result = parse_results(_mock_results("Acne", LOW_CONFIDENCE_THRESHOLD - 0.01))
        assert result["is_low_confidence"] is True

    def test_returns_five_predictions(self):
        from app.classifier import parse_results

        assert len(parse_results(_mock_results("Acne", 0.99))["top5"]) == 5

    def test_top5_has_correct_keys(self):
        from app.classifier import parse_results

        for pred in parse_results(_mock_results("Acne", 0.99))["top5"]:
            assert "condition" in pred
            assert "confidence" in pred

    def test_raises_on_empty_results(self):
        from app.classifier import parse_results

        with pytest.raises(RuntimeError):
            parse_results([])

    def test_raises_when_probs_is_none(self):
        from app.classifier import parse_results

        m = MagicMock()
        m.probs = None
        with pytest.raises(RuntimeError):
            parse_results([m])


# ── load_image ────────────────────────────────────────────────────────────────


class TestLoadImage:
    def test_loads_valid_jpeg(self, sample_image_bytes):
        from app.classifier import load_image

        assert isinstance(load_image(sample_image_bytes), Image.Image)

    def test_raises_on_invalid_bytes(self):
        from app.classifier import load_image

        with pytest.raises(ValueError, match="not a valid image"):
            load_image(b"not an image")

    def test_raises_on_empty_bytes(self):
        from app.classifier import load_image

        with pytest.raises(ValueError):
            load_image(b"")


# ── classify_skin_condition ───────────────────────────────────────────────────


class TestClassifySkinCondition:
    @patch("app.classifier.get_model")
    def test_returns_correct_result(self, mock_get_model, sample_image):
        from app.classifier import classify_skin_condition

        mock_model = MagicMock()
        mock_get_model.return_value = mock_model
        mock_model.return_value = _mock_results("Acne", 0.95)

        result = classify_skin_condition(sample_image)

        assert result["condition"] == "Acne"
        assert result["confidence"] == 95.0
        assert result["is_low_confidence"] is False

    @patch("app.classifier.get_model")
    def test_calls_model_with_verbose_false(self, mock_get_model, sample_image):
        from app.classifier import classify_skin_condition

        mock_model = MagicMock()
        mock_get_model.return_value = mock_model
        mock_model.return_value = _mock_results("Acne", 0.95)

        classify_skin_condition(sample_image)
        mock_model.assert_called_once_with(sample_image, verbose=False)

    @patch("app.classifier.get_model")
    def test_inference_exception_raises_runtime_error(self, mock_get_model, sample_image):
        from app.classifier import classify_skin_condition

        mock_model = MagicMock()
        mock_get_model.return_value = mock_model
        mock_model.side_effect = Exception("GPU error")

        with pytest.raises(RuntimeError, match="Model inference failed"):
            classify_skin_condition(sample_image)
```

---

**`tests\test_config.py`:**

```python
"""
test_config.py — Unit tests for app/config.py.
"""

from app.config import (
    HIGH_CONFIDENCE_THRESHOLD,
    LOW_CONFIDENCE_THRESHOLD,
    MAX_UPLOAD_SIZE_MB,
    MODERATE_CONFIDENCE_THRESHOLD,
    SUPPORTED_IMAGE_FORMATS,
    SUPPORTED_LANGUAGES,
    SUPPORTED_MIME_TYPES,
)


def test_thresholds_are_in_valid_range():
    for threshold in [LOW_CONFIDENCE_THRESHOLD, MODERATE_CONFIDENCE_THRESHOLD, HIGH_CONFIDENCE_THRESHOLD]:
        assert 0 < threshold < 1, f"{threshold} must be between 0 and 1 exclusive"


def test_threshold_ordering():
    assert LOW_CONFIDENCE_THRESHOLD < MODERATE_CONFIDENCE_THRESHOLD
    assert MODERATE_CONFIDENCE_THRESHOLD < HIGH_CONFIDENCE_THRESHOLD


def test_supported_formats_not_empty():
    assert len(SUPPORTED_IMAGE_FORMATS) > 0


def test_supported_mime_types_not_empty():
    assert len(SUPPORTED_MIME_TYPES) > 0


def test_languages_include_all_supported():
    assert "English" in SUPPORTED_LANGUAGES
    assert "Urdu" in SUPPORTED_LANGUAGES
    assert "Roman Urdu" in SUPPORTED_LANGUAGES


def test_max_upload_size_is_positive():
    assert MAX_UPLOAD_SIZE_MB > 0
```

Commit all tests:

```powershell
git add tests\
git commit -m "test: add 20 unit tests for classifier and config

- conftest.py: shared sample_image and sample_image_bytes fixtures
- TestParseResults (8): condition, confidence, top5 keys, is_low_confidence, errors
- TestLoadImage (3): valid JPEG, invalid bytes, empty bytes
- TestClassifySkinCondition (3): correct result, verbose=False, error propagation
- TestConfig (6): threshold range, ordering, formats, mime types, all three languages, upload size"
```

Run tests:

```powershell
pytest tests/ -v
```

All 20 should pass. Fix any failures before continuing.

---

### Step B-17 — `main.py` (at root, Branch 1 — placeholder recommendation)

Create `main.py` at the **project root** (not inside `app/`):

```python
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

# Must be the first Streamlit call in the script.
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
```

```powershell
git add main.py
git commit -m "refactor: rewrite entry point as main.py at project root

- Move from app/main.py to main.py — run with: streamlit run main.py
- Split flat script into single-responsibility functions:
  render_header, render_language_selector, render_image_upload,
  render_classification_result, render_top5, render_recommendation,
  render_disclaimer, main
- Add filetype content validation — checks MIME type from magic bytes,
  not just file extension
- Fix double image decode — PIL Image decoded once, passed to classifier
- Fix contradictory confidence UI — single conditional chain, never
  simultaneous green success + red error
- Add Normal skin special-case: 'skin appears normal'
- Move spinner inside col2 where results appear
- Add graceful error UI — no raw tracebacks exposed to users
- Replace all magic numbers with named constants from app.config
- Fix terminology: Detection->Classification, disease->condition
- Add Google-style docstrings to all functions
- render_recommendation shows placeholder — n8n wired in next branch"
```

Also delete the old `app/main.py`:

```powershell
git rm app\main.py
git commit -m "chore: remove app/main.py — entry point moved to root main.py"
```

---

### Step B-18 — `README.md`

Create `README.md` at project root. **In VS Code: confirm encoding is UTF-8** (bottom-right status bar):

```markdown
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
```

```powershell
git add README.md
git commit -m "docs: add README.md with complete setup and usage documentation"
```

---

### Step B-19 — Fix `main` branch README encoding

The `main` branch README has a UTF-16 encoding issue. Fix it:

```powershell
git stash
git checkout main

python -c "
with open('README.md', 'r', encoding='utf-16') as f:
    content = f.read()
with open('README.md', 'w', encoding='utf-8', newline='\n') as f:
    f.write(content)
print('Converted UTF-16 -> UTF-8')
"

git add README.md
git commit -m "fix: convert README.md from UTF-16 to UTF-8 encoding"
git push origin main

git checkout refactor/code-review-fixes
git stash pop 2>/dev/null
```

---

### Step B-20 — Lint, test, and push Branch 1

```powershell
ruff check .
```

Fix any issues ruff reports, then:

```powershell
pytest tests/ -v
# Expected: 20 passed
```

```powershell
streamlit run main.py
```

Verify manually:
- Title: "🔬 Skin Condition Classifier"
- Upload an acne image → result shows "Condition Identified: Acne"
- One confidence badge only
- Top 5 shows
- Placeholder recommendation shows
- No raw errors or tracebacks in UI

Press `Ctrl+C`.

```powershell
git push origin refactor/code-review-fixes
```

---

### Raise PR 1

Go to `https://github.com/etahir2005/skin-disease-detector`
→ **Compare & pull request**

- **Base:** `development`
- **Compare:** `refactor/code-review-fixes`
- **Title:** `refactor: apply code review fixes — restructure, rename, test, CI`

Fill in the PR template:

```
## What does this PR do?

Applies all findings from the Parts 1-3 code review. Zero new features —
pure refactoring, code quality improvements, and project infrastructure.

## Type of change
- [x] Refactor (no new functionality)
- [x] CI / tooling

## How to test
1. `pip install -r requirements.txt && pip install -e .`
2. `ruff check .` — should pass clean
3. `pytest tests/ -v` — 20 passed
4. `streamlit run main.py` — upload an image, verify classification result

## Checklist
- [x] pytest passes (20 tests)
- [x] ruff passes
- [x] No secrets in code
- [x] Docstrings updated
- [x] README.md updated
```

Click **Create pull request**.

GitHub Actions CI will run automatically. Verify both `lint` and `test` jobs go green.

---

## PART C — Branch 2: `feature/n8n-integration`

Branch from `refactor/code-review-fixes` — not from `development`.
This is required because Branch 2 calls functions that only exist after Branch 1.

```powershell
git checkout refactor/code-review-fixes
git checkout -b feature/n8n-integration
git branch
# * feature/n8n-integration
```

---

### Step C-1 — Update `main.py` (add real webhook call)

Replace the **entire** contents of `main.py`:

```python
"""
main.py — Streamlit web application for skin condition classification.

Entry point for the Skin Condition Classifier. Handles image upload,
validates file content, invokes the YOLOv8 classifier, displays results,
and fetches treatment recommendations from the n8n RAG pipeline.

Run:
    streamlit run main.py
"""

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

# Must be the first Streamlit call in the script.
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
        return None  # any other failure — degrade gracefully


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
```

---

### Step C-2 — Add `n8n/` folder

```powershell
mkdir n8n -Force
```

Move the exported JSON files from Downloads:

```powershell
Move-Item "C:\Users\eesha\Downloads\skin-condition-ingestion.json" "n8n\skin-condition-ingestion.json"
Move-Item "C:\Users\eesha\Downloads\skin-condition-recommendation.json" "n8n\skin-condition-recommendation.json"
```

Create `n8n\README.md`:

```markdown
# n8n Workflows

Exported workflow definitions for the Skin Condition Classifier.

## Files

| File | Purpose |
|---|---|
| `skin-condition-ingestion.json` | Scrapes DermNet NZ, embeds with BAAI/bge-base-en-v1.5, stores 609 vectors in Pinecone |
| `skin-condition-recommendation.json` | Webhook → Pinecone retrieval → Gemini 1.5 Flash → returns recommendation |

## Import Instructions

1. Install n8n: `npm install -g n8n`
2. Start n8n: `n8n start` → open `http://localhost:5678`
3. **Workflows** → **Add Workflow** → **Import from File**
4. Import `skin-condition-ingestion.json`
5. Repeat for `skin-condition-recommendation.json`
6. Re-add credentials (not exported for security):
   - Pinecone API key
   - Hugging Face API token
   - Google Gemini API key
7. The ingestion workflow has already run — **609 vectors** are in Pinecone.
   Do **not** re-run it unless you want to re-ingest.
8. Activate the **Skin Condition Recommendation** workflow.

## Webhook Contract

**POST** `http://localhost:5678/webhook/skin-recommend`

Request:
```json
{ "condition": "Acne", "language": "English" }
```

Response:
```json
{ "recommendation": "Acne is a common skin condition..." }
```

Supported languages: `English`, `Urdu`, `Roman Urdu`

## Pinecone Index

| Property | Value |
|---|---|
| Index name | skin-disease |
| Dimensions | 768 |
| Metric | cosine |
| Cloud | AWS us-east-1 |
| Vectors stored | 609 |
| Embedding model | BAAI/bge-base-en-v1.5 |
| Source | DermNet NZ (25 topic pages) |
```

---

### Step C-3 — Commit Branch 2

```powershell
git add main.py n8n\
git commit -m "feat: complete n8n recommendation integration

main.py:
- Add import requests
- Add fetch_recommendation(condition, language) — POSTs to n8n webhook
- Replace placeholder render_recommendation() with live implementation
  that calls Pinecone + Gemini via n8n and renders the result
- Add graceful fallback: ConnectionError / Timeout / any exception
  returns None and shows a placeholder instead of crashing
- Pass condition and language from main() into render_recommendation()
- Add N8N_WEBHOOK_URL, N8N_TIMEOUT_SECONDS imports from config

n8n/:
- skin-condition-ingestion.json — exported ingestion workflow
- skin-condition-recommendation.json — exported recommendation workflow
- n8n/README.md — import instructions, webhook contract, Pinecone details"
```

---

### Step C-4 — End-to-end test

Make sure n8n is running in a separate terminal (`n8n start`).

```powershell
ruff check .
pytest tests/ -v
streamlit run main.py
```

Full checklist:

| Test | Expected |
|---|---|
| App loads | No errors |
| Title | 🔬 Skin Condition Classifier |
| Upload acne JPEG | Result displays |
| Result label | "Condition Identified: Acne" |
| Confidence badge | One badge only — High or Moderate |
| Top 5 | Five conditions with percentages |
| Recommendation (English) | Real Gemini-generated text |
| Switch to Urdu + re-upload | Recommendation in Urdu script |
| Switch to Roman Urdu + re-upload | Recommendation in Latin-alphabet Urdu |
| Upload non-image file | "not a valid JPEG or PNG" error |
| Upload blurry image | Low confidence warning |
| Upload normal skin | "skin appears normal" |
| n8n stopped, re-upload | Placeholder message, no crash |
| Disclaimer | Shows at bottom |

---

### Step C-5 — Push Branch 2 and raise PR 2

```powershell
git push origin feature/n8n-integration
```

Go to GitHub → **Compare & pull request**

- **Base:** `development`
- **Compare:** `feature/n8n-integration`
- **Title:** `feat: complete n8n recommendation integration`

Fill in the PR template:

```
## What does this PR do?

Completes the RAG-powered treatment recommendation feature by wiring
the Streamlit app to the n8n workflow (Pinecone + Gemini 1.5 Flash).
Adds exported n8n workflow JSON files for version control.

Depends on: #<PR1_number> (refactor/code-review-fixes must merge first)

## Type of change
- [x] Feature (new functionality)

## How to test
1. Merge PR #<PR1_number> first
2. Start n8n: `n8n start`
3. Import workflows from n8n/ and activate the recommendation workflow
4. `streamlit run main.py`
5. Upload a skin image — recommendation should appear in English
6. Switch to Urdu — recommendation should appear in Urdu script
7. Switch to Roman Urdu — recommendation should appear in Latin-alphabet Urdu
8. Stop n8n — placeholder message should appear instead of an error

## Checklist
- [x] pytest passes (20 tests)
- [x] ruff passes
- [x] No secrets in code
- [x] n8n workflows exported and committed
- [x] n8n/README.md documents import steps and webhook contract
```

---

## PART D — Merge Order and Final Sync

### Merge sequence

```
1. Merge PR 1: refactor/code-review-fixes → development
2. Merge PR 2: feature/n8n-integration → development
3. Sync development → main
```

Wait for both CI checks to go green before merging each PR.

Use **Squash and merge** for clean history.

---

### After both PRs are merged

```powershell
git checkout main
git pull origin main

git merge --squash development
git commit -m "feat: complete skin condition classifier with n8n recommendation integration

- YOLOv8s classification model, 24 classes, 73.9% top-1 accuracy
- Streamlit UI with filetype validation, confidence thresholds, Normal detection
- n8n RAG pipeline: Pinecone + BAAI/bge-base-en-v1.5 + Gemini 1.5 Flash
- English, Urdu, and Roman Urdu recommendation support
- 20 unit tests, ruff linting, GitHub Actions CI
- Full project documentation"

git push origin main
```

---

### Sync local branches

```powershell
git checkout development
git pull origin development
git branch -d refactor/code-review-fixes
git branch -d feature/n8n-integration
```

---

## Quick Command Reference

```powershell
# Lint
ruff check .

# Test
pytest tests/ -v

# Run app
streamlit run main.py

# Run n8n
n8n start

# Full git flow
git checkout development
git pull origin development
git checkout -b refactor/code-review-fixes   # Branch 1
# ... make changes, commit ...
git push origin refactor/code-review-fixes

git checkout refactor/code-review-fixes
git checkout -b feature/n8n-integration      # Branch 2
# ... make changes, commit ...
git push origin feature/n8n-integration
```

---

## Professional Standards Applied

| Standard | Implementation |
|---|---|
| Branch naming | `refactor/` for refactoring, `feature/` for features |
| Commit messages | Conventional Commits format throughout |
| Linting | ruff — configured in pyproject.toml |
| Testing | pytest — 20 tests, fixtures in conftest.py |
| CI/CD | GitHub Actions — lint + test on every push and PR |
| Package structure | pyproject.toml + pip install -e . |
| Line endings | .gitattributes — LF everywhere, CRLF for .bat/.cmd |
| Secrets | .env gitignored, .env.example documented |
| File validation | filetype checks MIME type from magic bytes |
| Model caching | @st.cache_resource — loads once per server process |
| Error handling | No raw tracebacks in UI, specific exception types |
| Docstrings | Google style on all public functions |
| Type hints | str \| None, return types on all functions |
| Constants | All in config.py, no magic numbers in logic |
| Single responsibility | One function per concern, in both Python and notebooks |
| PR template | Checklist enforces standards on every PR |
| n8n version control | Workflows exported as JSON, credentials excluded |
