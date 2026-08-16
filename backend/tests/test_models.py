from app.models import Generation, Project, StylePreset


async def test_project_create(session):
    project = Project(name="Demo")
    session.add(project)
    await session.commit()
    await session.refresh(project)
    assert project.id is not None
    assert project.created_at is not None


async def test_generation_create(session):
    project = Project(name="Demo")
    session.add(project)
    await session.commit()
    await session.refresh(project)

    gen = Generation(project_id=project.id, prompt="a cat")
    session.add(gen)
    await session.commit()
    await session.refresh(gen)
    assert gen.id is not None
    assert gen.status == "pending"


async def test_style_preset_create(session):
    preset = StylePreset(name="Retrato", slug="retrato")
    session.add(preset)
    await session.commit()
    await session.refresh(preset)
    assert preset.id is not None
