# Suite Visual Profesional — Plan de Desarrollo TDD (Opción B)

> Derivado del análisis con idea-refine sobre `Propuesta_Evaluacion_Completa.pdf`.
> Fecha: Agosto 2026
> Autor: Facundo Nahuel Peralta

## Stack Definido

| Capa | Tecnología | Justificación |
|---|---|---|
| Backend API | **FastAPI** (Python 3.11+) | Async nativo, type hints, OpenAPI automático |
| Inferencia IA | **Stability AI API** (SDXL) + **OpenAI API** (CLIP para análisis de estilo) | Sin GPU propia, costo por imagen (~$0.002-0.008/img) |
| Frontend | **Next.js 14** (React, App Router) | SSR, server actions, UI moderna |
| Base de datos | **PostgreSQL** + **SQLAlchemy** (async) | Persistencia robusta, relaciones |
| Cache / Fila | **Redis** + **Celery** | Tareas asíncronas (generación puede tardar 5-30s) |
| Almacenamiento | **Cloudflare R2** (o AWS S3) | Assets generados, imágenes de referencia |
| Testing | **pytest** + **pytest-asyncio** + **httpx** (backend) / **Vitest** + **Playwright** (frontend) | TDD completo |

---

## Arquitectura de Alto Nivel

```
┌─────────────┐     ┌──────────────┐     ┌─────────────────┐
│   Next.js   │────▶│   FastAPI    │────▶│  Stability API  │
│   Frontend  │     │   Backend    │     │  (generación)   │
└─────────────┘     └──────┬───────┘     └─────────────────┘
                           │
              ┌────────────┼────────────┐
              ▼            ▼            ▼
         PostgreSQL      Redis        R2/S3
         (datos)      (colas)     (assets)
```

---

## Enfoque TDD

Cada fase sigue el ciclo:

1. **Red**: escribir tests que fallen (definir contrato esperado).
2. **Green**: implementar el mínimo código necesario para pasar los tests.
3. **Refactor**: limpiar manteniendo tests verdes.

Reglas para el agente de código:
- No escribir código de producción sin un test que lo justifique.
- Los tests de integración deben usar fixtures de base de datos en memoria (testcontainers) o transacciones rollback.
- Mockear siempre las APIs externas (Stability, OpenAI) en tests unitarios.
- Cada PR/fase debe dejar la suite completa en verde.

---

## Fases de Implementación

### FASE 0: Setup del Proyecto (~0.5 días)

| # | Tarea |
|---|---|
| 0.1 | Inicializar estructura: `backend/` + `frontend/` |
| 0.2 | Configurar `pyproject.toml`, `pytest.ini`, `.env.example` |
| 0.3 | Docker Compose: PostgreSQL, Redis, backend, frontend |
| 0.4 | CI base: lint (ruff), typecheck (mypy), test (pytest) |

**Tests de esta fase:**
- `test_config_loads`
- `test_db_connects`
- `test_redis_connects`

---

### FASE 1: Core Backend — Modelos y Persistencia (~1 día)

| # | Tarea |
|---|---|
| 1.1 | Modelos SQLAlchemy: `User`, `Project`, `Generation`, `StylePreset` |
| 1.2 | Repository pattern: CRUD para cada modelo |
| 1.3 | Migraciones con Alembic |

**Tests indispensables:**
- `test_user_create`
- `test_project_create`
- `test_generation_create`
- `test_user_repo_crud`
- `test_project_repo_crud`
- `test_migrations_up_down`

---

### FASE 2: Core Backend — Servicios de IA (~2 días)

| # | Tarea |
|---|---|
| 2.1 | **Style Analyzer Service**: recibe imagen, extrae estilo con CLIP / OpenAI Vision → devuelve JSON de atributos (paleta, mood, composición, tipo) |
| 2.2 | **Image Generator Service**: recibe prompt + estilo → genera imagen vía Stability API |
| 2.3 | **Preset Manager**: CRUD de presets de dirección de arte (retrato, producto, logo, social media) |
| 2.4 | **Celery Tasks**: tareas asíncronas para generación (no bloquear API) |

**Tests indispensables:**
- `test_analyze_returns_valid_attributes`
- `test_analyze_rejects_invalid_image`
- `test_analyze_handles_api_timeout`
- `test_generate_returns_image_url`
- `test_generate_applies_style_consistency`
- `test_generate_handles_api_error`
- `test_preset_create_read`
- `test_preset_default_presets_exist`
- `test_task_generation_completes`
- `test_task_handles_failure_gracefully`

---

### FASE 3: API Layer (~1 día)

| # | Tarea |
|---|---|
| 3.1 | `POST /api/projects` — crear proyecto |
| 3.2 | `POST /api/projects/{id}/analyze` — subir imagen → análisis de estilo |
| 3.3 | `POST /api/projects/{id}/generate` — generar imagen con estilo |
| 3.4 | `GET /api/projects/{id}/generations` — listar imágenes generadas |
| 3.5 | `GET /api/presets` — listar presets de dirección de arte |
| 3.6 | Auth básica (API key o JWT simple) |

**Tests indispensables:**
- `test_create_project_201`
- `test_create_project_422_validation`
- `test_analyze_image_200`
- `test_analyze_no_image_400`
- `test_generate_202_async`
- `test_generate_no_analysis_400`
- `test_list_generations_200`
- `test_list_generations_empty`
- `test_list_presets_200`
- `test_auth_required_401`
- `test_auth_valid_200`

---

### FASE 4: Frontend MVP (~2 días)

| # | Tarea |
|---|---|
| 4.1 | Layout base: sidebar + área de trabajo |
| 4.2 | Pantalla de Proyecto: upload de imagen de referencia |
| 4.3 | Pantalla de Análisis: muestra atributos extraídos (paleta, mood, etc.) |
| 4.4 | Pantalla de Generación: selector de preset + botón generar + galería de resultados |
| 4.5 | Pantalla de Presets: ver presets de dirección de arte |

**Tests indispensables:**
- `test_layout_renders`
- `test_upload_component_renders`
- `test_upload_sends_file`
- `test_analysis_displays_attributes`
- `test_generate_button_triggers`
- `test_gallery_displays_images`
- `test_presets_list_displays`

---

### FASE 5: Integración y E2E (~1 día)

| # | Tarea |
|---|---|
| 5.1 | Flujo completo: subir → analizar → generar → ver resultado |
| 5.2 | Manejo de errores end-to-end |
| 5.3 | Performance: tiempo de generación < 30s, uploads < 10MB |

**Tests indispensables:**
- `test_e2e_full_flow`
- `test_e2e_api_failure_shows_error`
- `test_generation_latency`

---

## Estructura de Tests

```
backend/
├── tests/
│   ├── conftest.py              # Fixtures DB, Redis, mock APIs
│   ├── test_models.py           # Modelos SQLAlchemy
│   ├── test_repositories.py     # CRUD repos
│   ├── test_style_analyzer.py   # Servicio de análisis de estilo
│   ├── test_image_generator.py  # Servicio de generación
│   ├── test_presets.py          # Presets de dirección de arte
│   ├── test_tasks.py            # Celery tasks
│   ├── test_api_projects.py     # Endpoints de proyecto
│   ├── test_api_generate.py     # Endpoints de generación
│   ├── test_api_auth.py         # Autenticación
│   └── test_e2e.py              # Flujo completo

frontend/
├── __tests__/
│   ├── components/              # Tests de componentes (Vitest)
│   ├── pages/                   # Tests de páginas (Vitest)
│   └── e2e/                     # Playwright E2E
```

---

## MVP Scope (Prototipo)

**Incluye:**
- Upload de imagen de referencia.
- Análisis automático de estilo (paleta, mood, composición).
- Generación de imágenes aplicando el estilo extraído.
- Presets de dirección de arte predefinidos.
- Galería de imágenes generadas.
- Auth básica por API key.

**No incluye (Not Doing):**
- Multiusuario con roles o billing.
- Editor de imágenes en canvas.
- Self-hosted GPU.
- Mobile app.
- Soporte para video.

---

## Riesgos y Mitigaciones

| Riesgo | Mitigación |
|---|---|
| Costos de API escalan rápido | Límites de uso, cache de resultados, optimizar prompts |
| Calidad inconsistente de generación | Validar con 50+ imágenes reales, ajustar negative prompts |
| Latencia alta (>30s) | Queue con progreso visible en frontend |
| Competencia directa (Adobe/Firefly) | Nicho: presets de dirección de arte para LATAM en español |

---

## Open Questions

1. ¿Stability AI o Replicate como API principal?
2. ¿Autenticación por API key simple o JWT?
3. ¿Deploy en Railway/Fly.io para backend + Vercel para frontend?
4. ¿Presupuesto mensual para APIs (~$50-200 USD para testing intensivo)?
5. ¿Español primero (LATAM) o bilingüe desde el MVP?
