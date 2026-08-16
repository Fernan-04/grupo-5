from io import BytesIO

from PIL import Image


def png_bytes(color: tuple[int, int, int] = (120, 60, 200), size: int = 8) -> bytes:
    buf = BytesIO()
    Image.new("RGB", (size, size), color).save(buf, format="PNG")
    return buf.getvalue()
