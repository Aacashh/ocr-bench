from __future__ import annotations
from PIL import Image, ImageOps
from typing import Any
import orjson
import os

Image.MAX_IMAGE_PIXELS = None  # allow large images

def load_image(path: str) -> Image.Image:
    img = Image.open(path)
    img = ImageOps.exif_transpose(img)
    return img

def save_json(path: str, data: Any) -> None:
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "wb") as f:
        f.write(orjson.dumps(data))

def read_json(path: str) -> Any:
    with open(path, "rb") as f:
        return orjson.loads(f.read())