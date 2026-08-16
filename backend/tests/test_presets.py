from app import repositories as repo
from app.services.presets import DEFAULT_PRESETS, seed_default_presets


async def test_preset_default_presets_exist(session):
    await seed_default_presets(session)
    presets = await repo.list_presets(session)
    assert len(presets) == len(DEFAULT_PRESETS)
    slugs = {p.slug for p in presets}
    assert {"retrato", "producto", "logo", "social-media"} <= slugs


async def test_seed_is_idempotent(session):
    await seed_default_presets(session)
    await seed_default_presets(session)
    assert len(await repo.list_presets(session)) == len(DEFAULT_PRESETS)
