import time
from pathlib import Path
import streamlit as st

from ocr_bench.utils.device import detect_device
from ocr_bench.adapters.models.tesseract import TesseractAdapter
from ocr_bench.adapters.models.easyocr import EasyOCRAdapter
from ocr_bench.adapters.models.doctr import DoctrAdapter
from ocr_bench.adapters.models.paddleocr import PaddleOCRAdapter
from ocr_bench.adapters.models.trocr import TrOCRAdapter
from ocr_bench.adapters.datasets.recognition_pairs import load_csv
from ocr_bench.evaluation import recognition_metrics as rmet
from ocr_bench.cache.disk_cache import DiskCache
from ocr_bench.tracking.store import TrackingStore
from ocr_bench.evaluation.reports import write_json, write_jsonl, write_csv

st.title("Benchmark")

cfg = st.session_state.get("config")
if not cfg:
    st.error("Config not initialized. Open Home first.")
    st.stop()

use_gpu = st.toggle("Use GPU (if available)", value=cfg["device"]["use_gpu"])  # UI toggle override
cfg["device"]["use_gpu"] = use_gpu
device = detect_device(prefer=use_gpu)
st.write({"device": device})

dataset_csv = st.text_input(
    "Recognition CSV (image,text)", value=str(Path(cfg["paths"]["data_dir"]) / "toy" / "toy.csv")
)
max_samples = st.number_input("Max samples (0 = all)", min_value=0, value=20, step=10)

model_choices = ["tesseract", "easyocr", "doctr", "paddleocr", "trocr"]
selected = st.multiselect("Models", model_choices, default=["tesseract"]) 
metrics_selected = st.multiselect("Metrics", ["CER", "WER", "NED"], default=["CER", "WER"]) 

reuse_cache = st.checkbox("Reuse cached predictions", value=True)

if st.button("Run benchmark"):
    # Load dataset
    rows = load_csv(dataset_csv)
    if max_samples and max_samples > 0:
        rows = rows[: max_samples]
    if not rows:
        st.error("No samples found in CSV")
        st.stop()

    # Prepare adapters
    def build_adapter(name: str):
        try:
            if name == "tesseract":
                return TesseractAdapter(tesseract_cmd=cfg["paths"].get("tesseract_cmd"))
            if name == "easyocr":
                return EasyOCRAdapter(lang_list=["en"], gpu=(device == "cuda"))
            if name == "doctr":
                return DoctrAdapter()
            if name == "paddleocr":
                return PaddleOCRAdapter(lang="en")
            if name == "trocr":
                return TrOCRAdapter()
        except Exception as e:
            st.warning(f"Skipping {name}: {e}")
            return None
        return None

    adapters = [(m, build_adapter(m)) for m in selected]
    adapters = [(m, a) for (m, a) in adapters if a is not None]
    if not adapters:
        st.error("No runnable adapters selected.")
        st.stop()

    cache = DiskCache(cfg["paths"]["cache_dir"]) 
    store = TrackingStore(cfg["paths"]["db_path"], cfg["paths"]["runs_dir"]) 

    results_table = []

    for (model_name, adapter) in adapters:
        adapter.load()
        start = time.time()
        preds_texts = []
        per_sample = []
        for row in rows:
            img_path = row["image_path"]
            key_params = {"device": device}
            key = cache.key_for(model_name, getattr(adapter, "version", "0"), key_params, img_path)
            if reuse_cache:
                cached = cache.get(key)
            else:
                cached = None
            if cached is None:
                pred = adapter.predict_batch([img_path], device=device)[0]
                cache.set(key, {"full_text": pred.full_text or ""})
                text = pred.full_text or ""
            else:
                text = cached.get("full_text", "")
            preds_texts.append(text)
            # metrics per sample
            recs = {}
            if "CER" in metrics_selected:
                recs["cer"] = rmet.cer(row["text"], text)
            if "WER" in metrics_selected:
                recs["wer"] = rmet.wer(row["text"], text)
            if "NED" in metrics_selected:
                recs["ned"] = rmet.ned(row["text"], text)
            per_sample.append({"id": row["id"], "ref": row["text"], "hyp": text, **recs})

        dur = time.time() - start
        # aggregate
        agg = {}
        if "CER" in metrics_selected:
            cer_vals = [x.get("cer", 0.0) for x in per_sample]
            agg["CER_mean"] = sum(cer_vals) / max(1, len(cer_vals))
        if "WER" in metrics_selected:
            wer_vals = [x.get("wer", 0.0) for x in per_sample]
            agg["WER_mean"] = sum(wer_vals) / max(1, len(wer_vals))
        if "NED" in metrics_selected:
            ned_vals = [x.get("ned", 0.0) for x in per_sample]
            agg["NED_mean"] = sum(ned_vals) / max(1, len(ned_vals))
        agg["samples"] = len(per_sample)
        agg["seconds"] = round(dur, 3)

        # Persist run
        run_id = store.start_run(
            rtype="benchmark",
            name=f"{model_name} on {Path(dataset_csv).name}",
            params={
                "dataset_csv": dataset_csv,
                "model": model_name,
                "device": device,
                "metrics": metrics_selected,
                "reuse_cache": reuse_cache,
            },
            tags={"task": "recognition"},
        )
        run = store.get_run(run_id)
        if run is not None:
            artifacts_dir = Path(run["artifacts_dir"])
            write_json(artifacts_dir / "metrics_summary.json", agg)
            write_jsonl(
                artifacts_dir / "predictions.jsonl",
                [
                    {"id": s["id"], "image": r["image_path"], "ref": s["ref"], "hyp": s["hyp"], "metrics": {k: s[k] for k in s.keys() if k in ("cer", "wer", "ned")}}
                    for s, r in zip(per_sample, rows)
                ],
            )
            write_csv(
                artifacts_dir / "per_sample.csv",
                [
                    {"id": s["id"], "ref": s["ref"], "hyp": s["hyp"], **{k: s.get(k) for k in ("cer", "wer", "ned")}}
                    for s in per_sample
                ],
                fieldnames=["id", "ref", "hyp", "cer", "wer", "ned"],
            )
            store.finish_run(run_id, status="completed", metrics=agg)

        row_out = {"model": model_name, **agg}
        results_table.append(row_out)

    st.subheader("Aggregate results")
    st.dataframe(results_table, use_container_width=True)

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