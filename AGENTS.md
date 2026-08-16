# Instrucciones para el agente (OpenBase / Claude Code / Codex)

Este archivo le "enseña" al agente cómo comportarse en este proyecto. Es persistente:
el agente lo lee siempre, así no hay que repetirle las instrucciones cada vez.

## Qué es este proyecto
**Suite Visual Profesional**: app que genera imágenes con IA aplicando dirección de arte.
Código en `backend/` (FastAPI) y `frontend/` (Next.js). Documentación en `README.md` y
`docs/`.

## 🎨 Tarea principal: GENERAR IMÁGENES por pedido

Cuando el usuario diga algo como **"genera una imagen de …"**, **"créame una imagen de …"**
o **"dibuja …"**, ejecuta el script de generación y muéstrale el archivo resultante.

### Comando a ejecutar
```bash
cd /home/openbase/Projects/backend
.venv-linux/bin/python scripts/generar_imagen.py "DESCRIPCION DEL USUARIO" --preset PRESET
```
- Sustituye `DESCRIPCION DEL USUARIO` por lo que pidió.
- `--preset` es **opcional**; valores válidos: `retrato`, `producto`, `logo`, `social-media`.
  Úsalo solo si el usuario menciona un estilo así.
- La imagen se guarda en `/home/openbase/Projects/generated/` (visible también en Windows).
  Dile al usuario la ruta del archivo generado.

### Primera vez (setup, una sola vez)
Si `.venv-linux` no existe en `backend/`, créalo e instala dependencias antes de generar:
```bash
cd /home/openbase/Projects/backend
python3 -m venv .venv-linux
.venv-linux/bin/pip install -e ".[ai]"
```

### Imágenes reales vs placeholder
- Sin clave → el script genera un **placeholder** (imagen de demo, sin costo).
- Para imágenes **reales**, debe existir `backend/.env` con:
  ```
  GOOGLE_API_KEY=<clave de Google AI Studio: https://aistudio.google.com>
  ```
  Con eso, el script usa **Google Gemini** automáticamente. No cambies el código para esto.

## Reglas generales
- El trabajo de código va en `backend/` o `frontend/`. No crees archivos sueltos en la raíz.
- Antes de tocar el backend, corre sus tests: `cd backend && .venv-linux/bin/python -m pytest -q`.
- Los tests deben quedar en verde. La IA externa siempre va mockeada en tests.
- Explica en una línea qué hiciste y dónde quedó el resultado.

## Visión (futuro)
Esta misma tarea de "generar imagen" será disparada **por voz**: el usuario dirá
"genera 3 variantes en estilo producto", el agente ejecuta, y el usuario aprueba/revisa
sin teclado. Ver `docs/ENTREGA-SUNDAI-OPENBASE.md`.
