from pathlib import Path
import streamlit as st
from ocr_bench.training.tesseract_integration import check_env, export_recognition_pairs_to_gt, build_tesstrain_command, run_tesstrain

st.title("Tesseract Training (tesstrain)")

cfg = st.session_state.get("config")
if not cfg:
    st.error("Config not initialized. Open Home first.")
    st.stop()

env = check_env()
st.write({k: ("✅" if v else "❌") for k, v in env.items()})

st.subheader("1) Prepare ground-truth from recognition pairs CSV")
# Default to toy dataset CSV if available
default_csv = Path(cfg["paths"]["data_dir"]) / "toy" / "toy.csv"
csv_path = st.text_input("CSV path (columns: image,text)", value=str(default_csv))
lang = st.text_input("Language code (lang)", value="eng")
corpus_out = Path(cfg["paths"]["data_dir"]) / "tesstrain_corpus"

if st.button("Export GT"):
    try:
        info = export_recognition_pairs_to_gt(Path(csv_path), corpus_out, lang=lang)
        st.success(f"Exported GT to {info['gt']}")
    except Exception as e:
        st.error(f"Export failed: {e}")

st.subheader("2) Launch training (tesstrain)")
base_model = st.text_input("Continue from base model (optional, e.g., eng.traineddata)", value="")
max_iter = st.number_input("Max iterations (optional)", min_value=0, value=0)

default_runs = Path(cfg["paths"]["runs_dir"]) / "tesseract"
run_dir = st.text_input("Output dir", value=str(default_runs))

if st.button("Start training"):
    if not env["tesstrain"]:
        st.error("tesstrain not found. Install the tesstrain Python package, or build its scripts.")
    else:
        cmd = build_tesstrain_command(
            lang=lang,
            corpus_dir=corpus_out,
            output_dir=Path(run_dir),
            base_model=base_model or None,
            max_iterations=int(max_iter) if max_iter else None,
        )
        log_path = Path(run_dir) / "logs" / "tesstrain.log"
        try:
            pid = run_tesstrain(cmd, log_path)
            st.success(f"Training started (PID {pid}). Logs: {log_path}")
            st.code(" ".join(cmd))
        except Exception as e:
            st.error(f"Failed to start training: {e}")

st.info("Note: Training uses tesstrain and Tesseract training tools (lstmtraining, combine_lang_model). See docs/tesseract_training.md for setup.")