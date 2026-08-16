import pytest
import pytest_asyncio
from httpx import ASGITransport, AsyncClient
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine
from sqlalchemy.pool import StaticPool

from app.db import Base, get_session
from app.deps import get_image_generator, get_style_analyzer
from app.main import app
from app.services.image_generator import MockImageGenerator
from app.services.presets import seed_default_presets
from app.services.style_analyzer import MockStyleAnalyzer

# Shared in-memory SQLite (StaticPool keeps a single connection alive so every
# session sees the same database).
TEST_DB_URL = "sqlite+aiosqlite://"


@pytest_asyncio.fixture
async def engine():
    eng = create_async_engine(
        TEST_DB_URL,
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    async with eng.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    yield eng
    await eng.dispose()


@pytest_asyncio.fixture
async def session_factory(engine):
    return async_sessionmaker(engine, expire_on_commit=False, class_=AsyncSession)


@pytest_asyncio.fixture
async def session(session_factory):
    async with session_factory() as s:
        yield s


@pytest_asyncio.fixture
async def client(session_factory):
    async def override_get_session():
        async with session_factory() as s:
            yield s

    app.dependency_overrides[get_session] = override_get_session
    # Always use the deterministic mocks in API tests, regardless of env keys.
    app.dependency_overrides[get_style_analyzer] = lambda: MockStyleAnalyzer()
    app.dependency_overrides[get_image_generator] = lambda: MockImageGenerator()
    async with session_factory() as s:
        await seed_default_presets(s)

    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as c:
        yield c
    app.dependency_overrides.clear()


@pytest.fixture
def auth_headers() -> dict:
    return {"X-API-Key": "dev-secret-key"}
