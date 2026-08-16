from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app import repositories as repo
from app.auth import require_api_key
from app.db import get_session
from app.schemas import PresetOut

router = APIRouter(
    prefix="/presets", tags=["presets"], dependencies=[Depends(require_api_key)]
)


@router.get("", response_model=list[PresetOut])
async def list_presets(
    session: AsyncSession = Depends(get_session),
) -> list[PresetOut]:
    return await repo.list_presets(session)  # type: ignore[return-value]
