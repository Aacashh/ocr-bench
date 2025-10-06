from __future__ import annotations
from pathlib import Path
from PIL import Image, ImageDraw
import csv


def ensure_toy_dataset(data_dir: Path) -> dict:
    root = data_dir / "toy"
    img_dir = root / "images"
    lbl_dir = root / "labels"
    img_dir.mkdir(parents=True, exist_ok=True)
    lbl_dir.mkdir(parents=True, exist_ok=True)

    samples = [
        ("toy_hello_world.png", "hello world"),
        ("toy_ocr_bench.png", "ocr bench"),
        ("toy_streamlit_app.png", "streamlit app"),
        ("toy_tesseract_test.png", "tesseract test"),
    ]
    for name, text in samples:
        path = img_dir / name
        if not path.exists():
            img = Image.new("RGB", (640, 160), color=(240, 240, 240))
            d = ImageDraw.Draw(img)
            d.text((20, 60), text, fill=(0, 0, 0))
            img.save(path)

    csv_path = root / "toy.csv"
    with open(csv_path, "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["image", "text"])
        for name, text in samples:
            w.writerow([str(img_dir / name), text])

    return {"root": str(root), "images": len(samples), "csv": str(csv_path)}