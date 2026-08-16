from sqlalchemy.ext.asyncio import AsyncSession

from app.models import StylePreset
from app.repositories import create_preset, get_preset_by_slug

DEFAULT_PRESETS = [
    {
        "name": "Retrato",
        "slug": "retrato",
        "description": "Retrato profesional con foco en el rostro e iluminación suave.",
        "prompt_template": "professional portrait, soft lighting, {subject}",
    },
    {
        "name": "Producto",
        "slug": "producto",
        "description": "Foto de producto tipo e-commerce, fondo limpio de estudio.",
        "prompt_template": "product photography, clean studio background, {subject}",
    },
    {
        "name": "Logo",
        "slug": "logo",
        "description": "Logo vectorial minimalista y plano.",
        "prompt_template": "minimalist flat vector logo, {subject}",
    },
    {
        "name": "Social Media",
        "slug": "social-media",
        "description": "Gráfica llamativa optimizada para redes sociales.",
        "prompt_template": "eye-catching bold social media graphic, {subject}",
    },
]


async def seed_default_presets(session: AsyncSession) -> list[StylePreset]:
    """Idempotently seed the art-direction presets (Fase 2.3)."""
    created: list[StylePreset] = []
    for preset in DEFAULT_PRESETS:
        if await get_preset_by_slug(session, preset["slug"]) is None:
            created.append(await create_preset(session, **preset))
    return created
