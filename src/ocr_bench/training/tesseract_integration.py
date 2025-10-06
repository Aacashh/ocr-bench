from __future__ import annotations
from pathlib import Path
from typing import Optional, Dict, List
import shutil
import subprocess
import sys
import os
from PIL import Image


def which(cmd: str) -> Optional[str]:
    return shutil.which(cmd)


def check_env() -> Dict[str, bool]:
    return {
        "tesseract": which("tesseract") is not None,
        "lstmtraining": which("lstmtraining") is not None,
        "combine_lang_model": which("combine_lang_model") is not None or which("combine_tessdata") is not None,
        "tesstrain": which("tesstrain") is not None or _has_tesstrain_module(),
    }


def _has_tesstrain_module() -> bool:
    try:
        import importlib
        return importlib.util.find_spec("tesstrain") is not None
    except Exception:
        return False


def export_recognition_pairs_to_gt(csv_path: Path, out_dir: Path, lang: str = "eng") -> Dict[str, str]:
    """Export a CSV with columns [image, text] to tesstrain ground-truth layout.

    Creates out_dir/gt with files: <lang>.exp0.N.png and matching .gt.txt
    Returns dict with paths.
    """
    import csv

    gt_dir = out_dir / "gt"
    gt_dir.mkdir(parents=True, exist_ok=True)

    with open(csv_path, "r", newline="") as f:
        reader = csv.DictReader(f)
        idx = 0
        for row in reader:
            img_path = Path(row["image"]).resolve()
            text = row["text"]
            # Normalize: ensure PNG format
            img = Image.open(img_path).convert("RGB")
            out_img = gt_dir / f"{lang}.exp0.{idx:06d}.png"
            img.save(out_img)
            with open(gt_dir / f"{lang}.exp0.{idx:06d}.gt.txt", "w", encoding="utf-8") as wf:
                wf.write(text)
            idx += 1

    return {"gt": str(gt_dir)}


def build_tesstrain_command(
    lang: str,
    corpus_dir: Path,
    output_dir: Path,
    base_model: Optional[str] = None,
    max_iterations: Optional[int] = None,
    debug_interval: Optional[int] = None,
) -> List[str]:
    """Build a tesstrain CLI call if tesstrain is installed as a CLI.
    Fallback to python -m tesstrain if CLI not found but module exists.
    """
    output_dir.mkdir(parents=True, exist_ok=True)
    gt_dir = corpus_dir / "gt"
    cmd: List[str]
    if which("tesstrain"):
        cmd = ["tesstrain"]
    else:
        cmd = [sys.executable, "-m", "tesstrain"]

    # Basic args: recognition training with given GT
    cmd += [
        "--lang", lang,
        "--data-dir", str(corpus_dir),
        "--model-output", str(output_dir / f"{lang}_custom"),
    ]
    if base_model:
        cmd += ["--continue-from", base_model]
    if max_iterations:
        cmd += ["--max-iterations", str(max_iterations)]
    if debug_interval is not None:
        cmd += ["--debug-interval", str(debug_interval)]
    return cmd


def run_tesstrain(cmd: List[str], log_path: Path) -> int:
    log_path.parent.mkdir(parents=True, exist_ok=True)
    with open(log_path, "w", encoding="utf-8") as lf:
        proc = subprocess.Popen(cmd, stdout=lf, stderr=subprocess.STDOUT)
        return proc.pid