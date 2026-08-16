from __future__ import annotations

import hashlib
from typing import Protocol, runtime_checkable


class GenerationError(Exception):
    """Raised when image generation fails."""


@runtime_checkable
class ImageGenerator(Protocol):
    async def generate(self, prompt: str, style: dict | None = None) -> str: ...


class MockImageGenerator:
    """Deterministic stand-in for Stability SDXL generation.

    Returns a placeholder image URL. A real ``StabilityImageGenerator`` would
    implement the same `generate` signature and swap in transparently.
    """

    async def generate(self, prompt: str, style: dict | None = None) -> str:
        if not prompt or not prompt.strip():
            raise GenerationError("prompt must not be empty")
        seed = hashlib.sha1(prompt.encode("utf-8")).hexdigest()[:12]
        return f"https://placehold.co/1024x1024/png?text={seed}"
