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