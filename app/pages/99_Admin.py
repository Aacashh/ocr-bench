import os
from pathlib import Path
import streamlit as st

st.title("Admin")

cfg = st.session_state.get("config")
if not cfg:
    st.error("Config not initialized. Open Home first.")
    st.stop()

cache_dir = Path(cfg["paths"]["cache_dir"]) / "predictions"
size = 0
if cache_dir.exists():
    for p in cache_dir.glob("*.json"):
        size += p.stat().st_size

st.write({"cache_files": len(list(cache_dir.glob('*.json'))) if cache_dir.exists() else 0, "size_bytes": size})

if st.button("Clear cache"):
    if cache_dir.exists():
        for p in cache_dir.glob("*.json"):
            try:
                p.unlink()
            except Exception:
                pass
    st.success("Cache cleared.")