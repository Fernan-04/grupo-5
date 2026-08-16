from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.db import Base, SessionLocal, engine
from app.routers import presets, projects
from app.services.presets import seed_default_presets


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Create schema and seed presets when running the real app.
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    async with SessionLocal() as session:
        await seed_default_presets(session)
    yield


app = FastAPI(
    title="Suite Visual Profesional API",
    version="0.1.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/api/health", tags=["health"])
async def health() -> dict:
    return {"status": "ok"}


app.include_router(projects.router, prefix="/api")
app.include_router(presets.router, prefix="/api")
