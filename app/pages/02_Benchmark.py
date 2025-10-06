import streamlit as st
from pathlib import Path
from ocr_bench.utils.device import detect_device
from ocr_bench.adapters.models.tesseract import TesseractAdapter
from ocr_bench.evaluation import recognition_metrics as rmet

st.title("Benchmark")

cfg = st.session_state.get("config")
if not cfg:
    st.error("Config not initialized. Open Home first.")
    st.stop()

use_gpu = st.toggle("Use GPU (if available)", value=cfg["device"]["use_gpu"])  # UI toggle override
cfg["device"]["use_gpu"] = use_gpu
device = detect_device(prefer=use_gpu)
st.write({"device": device})

dataset_root = st.text_input("Dataset path", value=str(Path(cfg["paths"]["data_dir"]) / "toy"))

if st.button("Run demo on toy dataset (Tesseract)"):
    img_dir = Path(dataset_root) / "images"
    # Fallback: if missing, guide user
    if not img_dir.exists():
        st.error("Toy dataset not found. Go to Home and click 'Create toy dataset'.")
    else:
        imgs = sorted([str(x) for x in img_dir.glob("*.png")])
        adapter = TesseractAdapter(tesseract_cmd=cfg["paths"].get("tesseract_cmd"))
        adapter.load()
        preds = adapter.predict_batch(imgs[:4], device=device)
        hyp = [p.full_text or "" for p in preds]
        # Very simple GT from filenames for demo (expected text in filename after '_')
        refs = [Path(p).stem.replace("toy_", "").replace("_", " ") for p in imgs[:4]]
        cer_vals = [rmet.cer(r, h) for r, h in zip(refs, hyp)]
        st.write({"CER_mean": sum(cer_vals) / max(1, len(cer_vals))})
        st.json({"pred_texts": hyp})