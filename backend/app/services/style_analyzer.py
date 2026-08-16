from __future__ import annotations

import hashlib
from io import BytesIO
from typing import Protocol, runtime_checkable

from PIL import Image, UnidentifiedImageError


class InvalidImageError(Exception):
    """Raised when the uploaded bytes are not a valid image."""


@runtime_checkable
class StyleAnalyzer(Protocol):
    async def analyze(self, image_bytes: bytes) -> dict: ...


_MOODS = ["vibrant", "calm", "moody", "bright", "muted"]
_COMPOSITIONS = ["rule-of-thirds", "centered", "symmetric", "diagonal"]


class MockStyleAnalyzer:
    """Deterministic stand-in for CLIP / OpenAI Vision analysis.

    Implements the same `analyze` contract a real ``OpenAIStyleAnalyzer`` would,
    so switching to the real provider does not touch any caller.
    """

    async def analyze(self, image_bytes: bytes) -> dict:
        if not image_bytes:
            raise InvalidImageError("empty image payload")
        try:
            Image.open(BytesIO(image_bytes)).verify()
        except (UnidentifiedImageError, OSError) as exc:
            raise InvalidImageError("not a valid image") from exc

        digest = hashlib.sha256(image_bytes).hexdigest()
        palette = [f"#{digest[i : i + 6]}" for i in (0, 6, 12)]
        mood = _MOODS[int(digest[12:14], 16) % len(_MOODS)]
        composition = _COMPOSITIONS[int(digest[14:16], 16) % len(_COMPOSITIONS)]
        return {
            "palette": palette,
            "mood": mood,
            "composition": composition,
            "type": "photograph",
        }
