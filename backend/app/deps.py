"""Service providers used with FastAPI ``Depends``.

Routers depend on the *interfaces* (``StyleAnalyzer`` / ``ImageGenerator``);
these providers return the mocked implementations. Tests can override them via
``app.dependency_overrides`` and production swaps them for the real providers
without touching the routers.
"""

from app.services.image_generator import ImageGenerator, MockImageGenerator
from app.services.style_analyzer import MockStyleAnalyzer, StyleAnalyzer


def get_style_analyzer() -> StyleAnalyzer:
    return MockStyleAnalyzer()


def get_image_generator() -> ImageGenerator:
    return MockImageGenerator()
