"""Tests for the automatic mock/Gemini provider selection in app.deps."""

from app.config import get_settings
from app.deps import get_image_generator, get_style_analyzer
from app.services.image_generator import MockImageGenerator
from app.services.style_analyzer import MockStyleAnalyzer


def test_factory_uses_mocks_without_key():
    get_settings.cache_clear()
    try:
        assert isinstance(get_style_analyzer(), MockStyleAnalyzer)
        assert isinstance(get_image_generator(), MockImageGenerator)
    finally:
        get_settings.cache_clear()


def test_factory_uses_gemini_with_key(monkeypatch):
    monkeypatch.setenv("GOOGLE_API_KEY", "fake-key-for-test")
    get_settings.cache_clear()
    try:
        from app.services.gemini import GeminiImageGenerator, GeminiStyleAnalyzer

        assert isinstance(get_style_analyzer(), GeminiStyleAnalyzer)
        assert isinstance(get_image_generator(), GeminiImageGenerator)
    finally:
        get_settings.cache_clear()
