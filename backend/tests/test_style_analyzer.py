import pytest

from app.services.style_analyzer import InvalidImageError, MockStyleAnalyzer
from tests._helpers import png_bytes


async def test_analyze_returns_valid_attributes():
    analyzer = MockStyleAnalyzer()
    attrs = await analyzer.analyze(png_bytes())
    assert set(attrs) >= {"palette", "mood", "composition", "type"}
    assert isinstance(attrs["palette"], list) and len(attrs["palette"]) == 3


async def test_analyze_rejects_invalid_image():
    analyzer = MockStyleAnalyzer()
    with pytest.raises(InvalidImageError):
        await analyzer.analyze(b"not-an-image")


async def test_analyze_rejects_empty():
    analyzer = MockStyleAnalyzer()
    with pytest.raises(InvalidImageError):
        await analyzer.analyze(b"")
