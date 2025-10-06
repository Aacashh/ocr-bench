import hashlib
from pathlib import Path
import orjson

def file_sha256(path: str | Path, chunk_size=1<<20) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        while True:
            chunk = f.read(chunk_size)
            if not chunk:
                break
            h.update(chunk)
    return h.hexdigest()

def dict_sha256(d: dict) -> str:
    return hashlib.sha256(orjson.dumps(d, option=orjson.OPT_SORT_KEYS)).hexdigest()