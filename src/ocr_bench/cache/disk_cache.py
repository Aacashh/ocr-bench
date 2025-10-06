from __future__ import annotations
from pathlib import Path
from typing import Optional
import orjson
from .hashing import dict_sha256, file_sha256

class DiskCache:
    def __init__(self, root: str):
        self.root = Path(root)
        (self.root / "predictions").mkdir(parents=True, exist_ok=True)

    def key_for(self, model_name: str, model_version: str, params: dict, image_path: str) -> str:
        return dict_sha256({
            "model": model_name, "ver": model_version,
            "params": params, "img": file_sha256(image_path)
        })

    def get(self, key: str) -> Optional[dict]:
        p = self.root / "predictions" / f"{key}.json"
        if p.exists():
            return orjson.loads(p.read_bytes())
        return None

    def set(self, key: str, value: dict) -> None:
        p = self.root / "predictions" / f"{key}.json"
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_bytes(orjson.dumps(value))