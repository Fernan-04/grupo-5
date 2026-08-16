from fastapi import APIRouter, Depends, File, HTTPException, UploadFile, status
from sqlalchemy.ext.asyncio import AsyncSession

from app import repositories as repo
from app.auth import require_api_key
from app.db import get_session
from app.deps import get_image_generator, get_style_analyzer
from app.schemas import (
    AnalysisOut,
    GenerateRequest,
    GenerationOut,
    ProjectCreate,
    ProjectOut,
)
from app.services.image_generator import GenerationError, ImageGenerator
from app.services.style_analyzer import InvalidImageError, StyleAnalyzer

router = APIRouter(
    prefix="/projects", tags=["projects"], dependencies=[Depends(require_api_key)]
)


@router.post("", response_model=ProjectOut, status_code=status.HTTP_201_CREATED)
async def create_project(
    payload: ProjectCreate, session: AsyncSession = Depends(get_session)
) -> ProjectOut:
    return await repo.create_project(session, name=payload.name)  # type: ignore[return-value]


@router.post("/{project_id}/analyze", response_model=AnalysisOut)
async def analyze_project(
    project_id: int,
    file: UploadFile | None = File(default=None),
    session: AsyncSession = Depends(get_session),
    analyzer: StyleAnalyzer = Depends(get_style_analyzer),
) -> AnalysisOut:
    project = await repo.get_project(session, project_id)
    if project is None:
        raise HTTPException(status_code=404, detail="Project not found")
    if file is None:
        raise HTTPException(status_code=400, detail="An image file is required")

    contents = await file.read()
    try:
        attributes = await analyzer.analyze(contents)
    except InvalidImageError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc

    await repo.set_project_style(session, project, attributes)
    return AnalysisOut(project_id=project.id, attributes=attributes)


@router.post(
    "/{project_id}/generate",
    response_model=GenerationOut,
    status_code=status.HTTP_202_ACCEPTED,
)
async def generate_image(
    project_id: int,
    payload: GenerateRequest,
    session: AsyncSession = Depends(get_session),
    generator: ImageGenerator = Depends(get_image_generator),
) -> GenerationOut:
    project = await repo.get_project(session, project_id)
    if project is None:
        raise HTTPException(status_code=404, detail="Project not found")
    if not project.style_attributes:
        raise HTTPException(
            status_code=400, detail="Project has no style analysis yet"
        )

    gen = await repo.create_generation(
        session,
        project_id=project.id,
        prompt=payload.prompt,
        preset_slug=payload.preset_slug,
        status="pending",
    )
    try:
        url = await generator.generate(payload.prompt, project.style_attributes)
    except GenerationError as exc:
        await repo.update_generation(session, gen, status="failed")
        raise HTTPException(status_code=502, detail=str(exc)) from exc

    return await repo.update_generation(  # type: ignore[return-value]
        session, gen, status="completed", image_url=url
    )


@router.get("/{project_id}/generations", response_model=list[GenerationOut])
async def list_generations(
    project_id: int, session: AsyncSession = Depends(get_session)
) -> list[GenerationOut]:
    project = await repo.get_project(session, project_id)
    if project is None:
        raise HTTPException(status_code=404, detail="Project not found")
    return await repo.list_generations(session, project_id)  # type: ignore[return-value]
