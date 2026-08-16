"""Service providers used with FastAPI ``Depends``.

Routers depend on the *interfaces* (``StyleAnalyzer`` / ``ImageGenerator``).
These providers auto-select the implementation:

- If ``GOOGLE_API_KEY`` is set  -> real Google Gemini providers.
- Otherwise                     -> deterministic mocks (no keys, no cost).

Tests override these via ``app.dependency_overrides`` and never hit the network.
"""

from app.config import get_settings
from app.services.image_generator import ImageGenerator, MockImageGenerator
from app.services.style_analyzer import MockStyleAnalyzer, StyleAnalyzer


def get_style_analyzer() -> StyleAnalyzer:
    settings = get_settings()
    if settings.google_api_key:
        from app.services.gemini import GeminiStyleAnalyzer

        return GeminiStyleAnalyzer(
            api_key=settings.google_api_key, model=settings.gemini_text_model
        )
    return MockStyleAnalyzer()


def get_image_generator() -> ImageGenerator:
    settings = get_settings()
    if settings.google_api_key:
        from app.services.gemini import GeminiImageGenerator

        return GeminiImageGenerator(
            api_key=settings.google_api_key, model=settings.gemini_image_model
        )
    return MockImageGenerator()
