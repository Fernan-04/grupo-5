import pytest

from app.services.image_generator import GenerationError, MockImageGenerator


async def test_generate_returns_image_url():
    gen = MockImageGenerator()
    url = await gen.generate("a red car", {"mood": "vibrant"})
    assert url.startswith("http")


async def test_generate_is_deterministic():
    gen = MockImageGenerator()
    assert await gen.generate("same prompt") == await gen.generate("same prompt")


async def test_generate_rejects_empty_prompt():
    gen = MockImageGenerator()
    with pytest.raises(GenerationError):
        await gen.generate("   ")
