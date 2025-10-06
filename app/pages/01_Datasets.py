from pathlib import Path
import streamlit as st

st.title("Datasets")

cfg = st.session_state.get("config")
if not cfg:
    st.error("Config not initialized. Open Home first.")
    st.stop()

st.subheader("Register a dataset path")
root = st.text_input("Dataset folder path", value=str(Path(cfg["paths"]["data_dir"]) / "toy"))
if st.button("Scan"):
    p = Path(root)
    images = sorted([str(x) for x in p.rglob("*.png")])
    if not images:
        st.warning("No PNG images found. Try running Quickstart on Home.")
    else:
        st.write({"images": images[:5], "count": len(images)})
        st.success("Dataset scanned. You can proceed to Benchmark.")