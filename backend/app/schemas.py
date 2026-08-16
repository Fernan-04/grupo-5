from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


class ProjectCreate(BaseModel):
    name: str = Field(min_length=1, max_length=200)


class ProjectOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    style_attributes: dict | None = None
    created_at: datetime


class AnalysisOut(BaseModel):
    project_id: int
    attributes: dict


class GenerateRequest(BaseModel):
    prompt: str = Field(min_length=1)
    preset_slug: str = ""


class GenerationOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    project_id: int
    prompt: str
    preset_slug: str
    status: str
    image_url: str | None
    created_at: datetime


class PresetOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    slug: str
    description: str
