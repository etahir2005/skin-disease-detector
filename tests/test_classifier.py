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