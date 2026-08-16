"""Genera una imagen a partir de una descripción y la guarda como archivo.

Uso:
    python backend/scripts/generar_imagen.py "un logo minimalista de una montaña"
    python backend/scripts/generar_imagen.py "retrato de un astronauta" --preset retrato
    python backend/scripts/generar_imagen.py "gato" --ref ruta/a/referencia.png

- Si `GOOGLE_API_KEY` está en `backend/.env` -> usa Google Gemini (imagen real).
- Si no -> genera un placeholder local (para demo sin clave ni costo).
- La imagen se guarda en la carpeta `generated/` en la raíz del proyecto
  (visible tanto en Windows como dentro del contenedor Openbase).

Ejecutar desde la carpeta `backend/` para que cargue `.env`.
"""

from __future__ import annotations

import argparse
import asyncio
import base64
import datetime as dt
from pathlib import Path

from app.config import get_settings
from app.deps import get_image_generator, get_style_analyzer

REPO_ROOT = Path(__file__).resolve().parents[2]
OUTPUT_DIR = REPO_ROOT / "generated"


def _save_placeholder(path: Path, prompt: str) -> None:
    """Crea un PNG local con el texto del prompt (modo demo sin clave)."""
    from PIL import Image, ImageDraw

    img = Image.new("RGB", (1024, 1024), (24, 26, 34))
    draw = ImageDraw.Draw(img)
    draw.rectangle([40, 40, 984, 984], outline=(79, 124, 255), width=4)
    draw.text((60, 80), "Suite Visual — PLACEHOLDER", fill=(154, 164, 178))
    # Envuelve el prompt en varias líneas.
    words, line, y = prompt.split(), "", 480
    for word in words:
        if len(line) + len(word) > 40:
            draw.text((60, y), line, fill=(230, 230, 230))
            y, line = y + 40, word
        else:
            line = f"{line} {word}".strip()
    if line:
        draw.text((60, y), line, fill=(230, 230, 230))
    draw.text((60, 900), "(sin GOOGLE_API_KEY: imagen simulada)", fill=(138, 143, 153))
    img.save(path)


async def _run(prompt: str, preset: str | None, ref: str | None) -> Path:
    settings = get_settings()
    generator = get_image_generator()

    style = None
    if ref:
        analyzer = get_style_analyzer()
        style = await analyzer.analyze(Path(ref).read_bytes())

    full_prompt = f"{prompt} (estilo: {preset})" if preset else prompt
    result = await generator.generate(full_prompt, style)

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    stamp = dt.datetime.now().strftime("%Y%m%d_%H%M%S")
    out = OUTPUT_DIR / f"img_{stamp}.png"

    if result.startswith("data:"):
        out.write_bytes(base64.b64decode(result.split(",", 1)[1]))
    else:
        # El mock devuelve una URL; generamos un placeholder local.
        _save_placeholder(out, full_prompt)

    provider = "gemini" if settings.google_api_key else "mock/placeholder"
    print(f"[OK] Imagen generada con {provider}: {out}")
    return out


def main() -> None:
    parser = argparse.ArgumentParser(description="Genera una imagen desde una descripción.")
    parser.add_argument("prompt", help="Descripción de la imagen a generar")
    parser.add_argument("--preset", help="Preset de estilo (retrato, producto, logo, social-media)")
    parser.add_argument("--ref", help="Ruta a una imagen de referencia (opcional)")
    args = parser.parse_args()
    asyncio.run(_run(args.prompt, args.preset, args.ref))


if __name__ == "__main__":
    main()
