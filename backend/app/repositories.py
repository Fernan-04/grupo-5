"""Async CRUD helpers (repository pattern) for each model."""

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models import Generation, Project, StylePreset


# --------------------------------------------------------------------------- #
# Project
# --------------------------------------------------------------------------- #
async def create_project(
    session: AsyncSession, name: str, style_attributes: dict | None = None
) -> Project:
    project = Project(name=name, style_attributes=style_attributes)
    session.add(project)
    await session.commit()
    await session.refresh(project)
    return project


async def get_project(session: AsyncSession, project_id: int) -> Project | None:
    return await session.get(Project, project_id)


async def set_project_style(
    session: AsyncSession, project: Project, attributes: dict
) -> Project:
    project.style_attributes = attributes
    await session.commit()
    await session.refresh(project)
    return project


# --------------------------------------------------------------------------- #
# Generation
# --------------------------------------------------------------------------- #
async def create_generation(
    session: AsyncSession,
    project_id: int,
    prompt: str,
    preset_slug: str = "",
    status: str = "pending",
    image_url: str | None = None,
) -> Generation:
    gen = Generation(
        project_id=project_id,
        prompt=prompt,
        preset_slug=preset_slug,
        status=status,
        image_url=image_url,
    )
    session.add(gen)
    await session.commit()
    await session.refresh(gen)
    return gen


async def update_generation(
    session: AsyncSession,
    gen: Generation,
    *,
    status: str | None = None,
    image_url: str | None = None,
) -> Generation:
    if status is not None:
        gen.status = status
    if image_url is not None:
        gen.image_url = image_url
    await session.commit()
    await session.refresh(gen)
    return gen


async def list_generations(session: AsyncSession, project_id: int) -> list[Generation]:
    result = await session.execute(
        select(Generation)
        .where(Generation.project_id == project_id)
        .order_by(Generation.id)
    )
    return list(result.scalars().all())


# --------------------------------------------------------------------------- #
# StylePreset
# --------------------------------------------------------------------------- #
async def create_preset(
    session: AsyncSession,
    name: str,
    slug: str,
    description: str = "",
    prompt_template: str = "",
) -> StylePreset:
    preset = StylePreset(
        name=name, slug=slug, description=description, prompt_template=prompt_template
    )
    session.add(preset)
    await session.commit()
    await session.refresh(preset)
    return preset


async def get_preset_by_slug(session: AsyncSession, slug: str) -> StylePreset | None:
    result = await session.execute(select(StylePreset).where(StylePreset.slug == slug))
    return result.scalar_one_or_none()


async def list_presets(session: AsyncSession) -> list[StylePreset]:
    result = await session.execute(select(StylePreset).order_by(StylePreset.id))
    return list(result.scalars().all())
