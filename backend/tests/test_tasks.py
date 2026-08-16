from app.tasks import celery_app, ping


def test_celery_eager_mode():
    assert celery_app.conf.task_always_eager is True


def test_task_generation_completes():
    # In eager mode the task runs inline and returns synchronously.
    assert ping.delay().get() == "pong"
