from app import repositories as repo


async def test_project_repo_crud(session):
    project = await repo.create_project(session, name="P1")
    assert project.id is not None

    fetched = await repo.get_project(session, project.id)
    assert fetched is not None and fetched.name == "P1"

    updated = await repo.set_project_style(session, fetched, {"mood": "calm"})
    assert updated.style_attributes == {"mood": "calm"}


async def test_generation_repo_crud(session):
    project = await repo.create_project(session, name="P1")
    gen = await repo.create_generation(session, project_id=project.id, prompt="x")
    assert gen.status == "pending"

    gen = await repo.update_generation(
        session, gen, status="completed", image_url="http://img"
    )
    assert gen.status == "completed"

    gens = await repo.list_generations(session, project.id)
    assert len(gens) == 1


async def test_preset_repo_crud(session):
    preset = await repo.create_preset(session, name="Logo", slug="logo")
    assert preset.id is not None

    found = await repo.get_preset_by_slug(session, "logo")
    assert found is not None and found.name == "Logo"
    assert len(await repo.list_presets(session)) == 1
