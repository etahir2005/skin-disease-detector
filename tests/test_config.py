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
    for threshold in [
        LOW_CONFIDENCE_THRESHOLD,
        MODERATE_CONFIDENCE_THRESHOLD,
        HIGH_CONFIDENCE_THRESHOLD,
    ]:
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
