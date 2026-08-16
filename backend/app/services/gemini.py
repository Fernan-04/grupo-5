"""Real AI providers backed by Google Gemini (Google AI Studio).

These implement the same ``StyleAnalyzer`` / ``ImageGenerator`` contracts as the
mocks, so enabling them is just a matter of setting ``GOOGLE_API_KEY`` (see
``app/deps.py``). The ``google-genai`` SDK is imported lazily so the app still
runs with the mocks when the package is not installed.

Note: model names and response modalities follow the current Gemini API. If
Google renames a model, override ``GEMINI_TEXT_MODEL`` / ``GEMINI_IMAGE_MODEL``
in the environment.
"""

from __future__ import annotations

import asyncio
import base64
import json
from io import BytesIO

from PIL import Image, UnidentifiedImageError

from app.services.image_generator import GenerationError
from app.services.style_analyzer import InvalidImageError

_ANALYZE_PROMPT = (
    "Eres un director de arte. Analiza el estilo visual de esta imagen y responde "
    "ÚNICAMENTE con JSON válido con exactamente estas claves: "
    '"palette" (lista de 3 colores hex como "#rrggbb"), '
    '"mood" (una palabra), "composition" (una palabra), "type" (una palabra). '
    "Sin texto adicional ni explicaciones."
)


class GeminiStyleAnalyzer:
    """Style analysis via a Gemini multimodal (vision) model."""

    def __init__(self, api_key: str, model: str) -> None:
        from google import genai  # lazy import

        self._client = genai.Client(api_key=api_key)
        self._model = model

    async def analyze(self, image_bytes: bytes) -> dict:
        if not image_bytes:
            raise InvalidImageError("empty image payload")
        try:
            Image.open(BytesIO(image_bytes)).verify()
        except (UnidentifiedImageError, OSError) as exc:
            raise InvalidImageError("not a valid image") from exc
        return await asyncio.to_thread(self._analyze_sync, image_bytes)

    def _analyze_sync(self, image_bytes: bytes) -> dict:
        from google.genai import types

        resp = self._client.models.generate_content(
            model=self._model,
            contents=[
                types.Part.from_bytes(data=image_bytes, mime_type="image/png"),
                _ANALYZE_PROMPT,
            ],
            config=types.GenerateContentConfig(response_mime_type="application/json"),
        )
        data = json.loads(resp.text)
        return {
            "palette": data.get("palette", []),
            "mood": data.get("mood", ""),
            "composition": data.get("composition", ""),
            "type": data.get("type", ""),
        }


class GeminiImageGenerator:
    """Image generation via a Gemini image model.

    Returns a ``data:image/png;base64,...`` URI so it renders directly in an
    ``<img>`` tag with no extra storage. For production, swap this for an
    uploader to R2/S3 that returns a public URL.
    """

    def __init__(self, api_key: str, model: str) -> None:
        from google import genai  # lazy import

        self._client = genai.Client(api_key=api_key)
        self._model = model

    async def generate(self, prompt: str, style: dict | None = None) -> str:
        if not prompt or not prompt.strip():
            raise GenerationError("prompt must not be empty")
        full_prompt = self._build_prompt(prompt, style)
        return await asyncio.to_thread(self._generate_sync, full_prompt)

    @staticmethod
    def _build_prompt(prompt: str, style: dict | None) -> str:
        parts = [prompt]
        if style:
            if style.get("mood"):
                parts.append(f"mood: {style['mood']}")
            palette = style.get("palette")
            if palette:
                parts.append("color palette: " + ", ".join(map(str, palette)))
            if style.get("composition"):
                parts.append(f"composition: {style['composition']}")
        return ". ".join(parts)

    def _generate_sync(self, prompt: str) -> str:
        from google.genai import types

        try:
            resp = self._client.models.generate_content(
                model=self._model,
                contents=[prompt],
                config=types.GenerateContentConfig(
                    response_modalities=["TEXT", "IMAGE"]
                ),
            )
        except Exception as exc:  # SDK/network/quota errors
            raise GenerationError(f"gemini generation failed: {exc}") from exc

        image_bytes = self._extract_image(resp)
        if image_bytes is None:
            raise GenerationError("gemini returned no image")
        encoded = base64.b64encode(image_bytes).decode("ascii")
        return f"data:image/png;base64,{encoded}"

    @staticmethod
    def _extract_image(resp: object) -> bytes | None:
        for candidate in getattr(resp, "candidates", None) or []:
            content = getattr(candidate, "content", None)
            for part in getattr(content, "parts", None) or []:
                inline = getattr(part, "inline_data", None)
                data = getattr(inline, "data", None)
                if data:
                    return data
        return None
