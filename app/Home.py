import os
from pathlib import Path
import streamlit as st

from ocr_bench.version import __version__
from ocr_bench.utils.device import detect_device
from ocr_bench.utils.logging import setup_logging
from ocr_bench.utils.io import save_json
from ocr_bench.utils.image_ops import ensure_toy_dataset

st.set_page_config(page_title="OCR Bench", layout="wide")

PROJECT_ROOT = Path(__file__).resolve().parents[1]

# Default config in session state
if "config" not in st.session_state:
    st.session_state["config"] = {
        "paths": {
            "root": str(PROJECT_ROOT),
            "data_dir": str(PROJECT_ROOT / "data"),
            "runs_dir": str(PROJECT_ROOT / "runs"),
            "cache_dir": str(PROJECT_ROOT / ".ocr_bench" / "cache"),
            "models_dir": str(PROJECT_ROOT / "models"),
            "db_path": str(PROJECT_ROOT / ".ocr_bench" / "ocr_bench.db"),
            "tesseract_cmd": None,
        },
        "device": {
            "use_gpu": False,
            "mixed_precision": False,
            "num_workers": 0,
            "torch_threads": 4,
        },
        "eval": {
            "task": "end_to_end",
            "iou_thresholds": [0.5, 0.75],
            "text_match": "ned",
            "text_threshold": 0.5,
        },
    }

cfg = st.session_state["config"]
# Ensure directories
Path(cfg["paths"]["cache_dir"]).mkdir(parents=True, exist_ok=True)
Path(cfg["paths"]["runs_dir"]).mkdir(parents=True, exist_ok=True)
Path(cfg["paths"]["data_dir"]).mkdir(parents=True, exist_ok=True)

logger = setup_logging(str(PROJECT_ROOT / ".ocr_bench" / "logs"))

st.title("OCR Bench")
st.caption("Streamlit toolkit for OCR benchmarking, evaluation, training, and dataset review.")

left, right = st.columns([2, 1])
with left:
    st.subheader("Environment")
    device_toggle = st.toggle("Use GPU (if available)", value=cfg["device"]["use_gpu"])
    cfg["device"]["use_gpu"] = device_toggle
    device = detect_device(prefer=device_toggle)
    st.write({"version": __version__, "device": device, "project_root": str(PROJECT_ROOT)})

    st.subheader("Paths")
    st.text_input("Data directory", key="data_dir", value=cfg["paths"]["data_dir"], on_change=lambda: cfg["paths"].update({"data_dir": st.session_state["data_dir"]}))
    st.text_input("Runs directory", key="runs_dir", value=cfg["paths"]["runs_dir"], on_change=lambda: cfg["paths"].update({"runs_dir": st.session_state["runs_dir"]}))
    st.text_input("Cache directory", key="cache_dir", value=cfg["paths"]["cache_dir"], on_change=lambda: cfg["paths"].update({"cache_dir": st.session_state["cache_dir"]}))

with right:
    st.subheader("Quickstart")
    if st.button("Create toy dataset"):
        toy_info = ensure_toy_dataset(Path(cfg["paths"]["data_dir"]))
        save_json(str(PROJECT_ROOT / ".ocr_bench" / "toy_info.json"), toy_info)
        st.success(f"Toy dataset ready at {toy_info['root']}")
    st.write("Then open 'Benchmark' page to run a demo.")

st.divider()
st.write("Navigate using the sidebar pages: Overview, Datasets, Benchmark, Train, Results, Annotate, Admin.")