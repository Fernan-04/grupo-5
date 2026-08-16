# Suite Visual Profesional — Esqueleto Full-Stack (MVP / TDD)

Prototipo de una suite de generación de imágenes con **dirección de arte**: subes una
imagen de referencia, el sistema **analiza su estilo**, y **genera** nuevas imágenes
aplicando ese estilo y un preset. Construido con TDD como un *walking skeleton* de punta
a punta.

> **IA simulada**: los servicios de análisis y generación usan mocks deterministas detrás
> de una interfaz. No requiere claves ni costo. Pasar a **Stability AI / OpenAI** reales =
> rellenar las claves en `.env` e implementar una clase detrás de la interfaz existente
> (sin tocar los routers). Ver `docs/ideas/suite-visual-profesional-plan.md`.

## Stack

- **Backend**: FastAPI + SQLAlchemy 2.0 (async) + Celery (eager) — Python 3.11+
- **Frontend**: Next.js 14 (App Router, TypeScript)
- **Infra**: PostgreSQL + Redis (Docker Compose)
- **Tests**: pytest (backend) · Vitest + React Testing Library (frontend) · Playwright (smoke E2E)

## Estructura

```
backend/    FastAPI: modelos, repos, servicios IA (mock), API, auth X-API-Key, tests
frontend/   Next.js: layout, Upload → Analysis → Generate → Gallery, cliente API, tests
docker-compose.yml   Postgres + Redis + backend + frontend
```

## Flujo

`subir imagen → POST /analyze (atributos de estilo) → POST /generate → GET /generations (galería)`

## Cómo correr los tests

**Backend** (31 tests):
```bash
cd backend
python -m venv .venv
.venv\Scripts\activate            # Windows  (o: source .venv/bin/activate)
pip install -e ".[dev]"
pytest -q
ruff check .
```

**Frontend** (9 tests):
```bash
cd frontend
npm install
npm test
```

## Cómo correr la app

```bash
# 1. Infraestructura
docker compose up -d db redis

# 2. Backend  -> http://localhost:8000/docs
cd backend && uvicorn app.main:app --reload

# 3. Frontend -> http://localhost:3000
cd frontend && npm run dev
```

En la UI: sube una imagen → verás los atributos de estilo → elige un preset y un prompt →
**Generar** → la imagen (placeholder) aparece en la galería.

Auth: todas las rutas `/api/*` (salvo `/api/health`) requieren el header `X-API-Key`
(por defecto `dev-secret-key`, configurable en `backend/.env`).

Alternativa: `docker compose up --build` levanta los 4 servicios.

## Migraciones (Alembic)

```bash
cd backend
alembic upgrade head          # aplica el esquema
alembic revision --autogenerate -m "cambio"   # nueva migración tras editar modelos
```
Los tests usan `create_all` (SQLite en memoria), independientes de las migraciones.

## Pasar a IA real (siguiente iteración)

1. Pon `STABILITY_API_KEY` / `OPENAI_API_KEY` en `backend/.env`.
2. Implementa `StabilityImageGenerator` / `OpenAIStyleAnalyzer` con la misma firma que
   los `Protocol` en `app/services/`.
3. Cámbialos en `app/deps.py`. Los routers y tests no cambian.

## Fuera de alcance de este esqueleto

Suite de tests exhaustiva, Celery async con worker real, integración real Stability/OpenAI,
almacenamiento R2/S3, CI, deploy (Railway/Fly + Vercel), multiusuario/JWT/billing, editor
en canvas. Ver el plan completo en `docs/ideas/`.
