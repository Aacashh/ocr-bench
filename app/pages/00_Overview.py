from pathlib import Path
import streamlit as st

from ocr_bench.version import __version__
from ocr_bench.utils.device import detect_device

st.title("Overview")

cfg = st.session_state.get("config")
if not cfg:
    st.error("Config not initialized. Open Home first.")
else:
    device = detect_device(prefer=cfg["device"]["use_gpu"]) if cfg else "cpu"
    st.write({"version": __version__, "device": device})
    tesseract_cmd = st.text_input("Tesseract path (optional)", value=cfg["paths"].get("tesseract_cmd") or "")
    if tesseract_cmd:
        cfg["paths"]["tesseract_cmd"] = tesseract_cmd
    st.success("Environment looks good! Use the Quickstart on Home to generate a toy dataset.")