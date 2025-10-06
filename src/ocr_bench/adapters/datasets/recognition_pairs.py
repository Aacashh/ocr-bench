from __future__ import annotations
from pathlib import Path
from typing import List, Dict
import csv


def load_csv(csv_path: str | Path) -> List[Dict]:
    """Load a CSV with columns [image, text] and return list of dicts.
    Each item: {id, image_path, text}
    """
    rows: List[Dict] = []
    csv_path = Path(csv_path)
    with open(csv_path, "r", newline="") as f:
        reader = csv.DictReader(f)
        idx = 0
        for row in reader:
            img = str(Path(row["image"]).resolve())
            txt = row["text"]
            rid = f"{csv_path.stem}-{idx:06d}"
            rows.append({"id": rid, "image_path": img, "text": txt})
            idx += 1
    return rows