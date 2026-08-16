from app.config import Settings, get_settings


def test_config_loads():
    settings = get_settings()
    assert settings.api_key
    assert settings.database_url


def test_config_defaults_eager():
    assert Settings().celery_task_always_eager is True
