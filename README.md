# OCR Bench (Streamlit)

A robust, feature-rich Streamlit application and Python toolkit for:
- Benchmarking OCR models (detection, recognition, end-to-end)
- Measuring accuracy (CER, WER, NED, detection PR/F1/AP, E2E metrics)
- Fine-tuning selected models (docTR, TrOCR; PaddleOCR orchestrated)
- Reviewing and managing datasets (ICDAR, COCO-Text, Label Studio, recognition pairs, custom wizards)
- Tracking experiments and exporting rich reports

CPU-first by default with optional GPU toggle. Designed to run on Ubuntu and Windows.

## Highlights
- Tesseract training integration via tesstrain (export ground-truth + launch training)
- Pluggable model adapters: Tesseract, EasyOCR, docTR, PaddleOCR, TrOCR (extensible)
- Dataset registry with multiple label formats and previews
- Caching of predictions (content-addressed) to avoid recomputation
- Comprehensive metrics and error analysis galleries
- Training UI for fine-tuning supported models; checkpoints and ONNX/TorchScript exports
- Local SQLite run tracking with artifact directories; optional MLflow/W&B hooks
- Clean architecture, tests, pre-commit hooks, and docs

## Quickstart (Ubuntu)
1) Create environment (CPU-first)
   conda env create -f environment.yml
   conda activate ocr-bench

2) Run the app
   streamlit run app/Home.py

3) Register a dataset on the Datasets page and try Benchmark with Tesseract/EasyOCR.

## Quickstart (Windows)
1) Install Tesseract separately and note the tesseract.exe path.
2) Create environment
   conda env create -f environment-windows.yml
   conda activate ocr-bench
3) Run the app
   streamlit run app/Home.py
4) Set the Tesseract path in the Overview page if not auto-detected.

## Repository layout
- app/: Streamlit app (multi-page)
- src/ocr_bench/: Core library (adapters, datasets, metrics, cache, utils)
- tests/: Unit tests and fixtures
- docs/: Documentation
- data/toy/: Small toy dataset for smoke tests

## Notes
- This project defaults to CPU to ensure portability. If CUDA is detected, you can toggle GPU in the UI.
- Some backends download pretrained weights on first use; offline mode is partially supported via local caches.
- For Windows: pycocotools may require the pycocotools-windows wheel; the app falls back to pure-Python AP if missing.

## License
MIT