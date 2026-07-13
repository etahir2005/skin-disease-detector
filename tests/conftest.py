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
