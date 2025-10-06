from pathlib import Path
import streamlit as st
from ocr_bench.tracking.store import TrackingStore
import json

st.title("Results")

cfg = st.session_state.get("config")
if not cfg:
    st.error("Config not initialized. Open Home first.")
    st.stop()

store = TrackingStore(cfg["paths"]["db_path"], cfg["paths"]["runs_dir"]) 
runs = store.list_runs(limit=200)

st.subheader("Run history")
st.dataframe(
    [
        {
            "id": r["id"],
            "type": r["type"],
            "name": r["name"],
            "status": r["status"],
            "started": r["started_at"],
            "metrics": r.get("metrics", {}),
        }
        for r in runs
    ],
    use_container_width=True,
)

st.subheader("Compare runs")
ids = [r["id"] for r in runs]
sel = st.multiselect("Select runs to compare", ids)

def metric_cols(run):
    m = run.get("metrics", {}) or {}
    return {
        "CER_mean": m.get("CER_mean"),
        "WER_mean": m.get("WER_mean"),
        "NED_mean": m.get("NED_mean"),
        "samples": m.get("samples"),
        "seconds": m.get("seconds"),
    }

if sel:
    table = []
    for rid in sel:
        r = store.get_run(rid)
        if not r:
            continue
        row = {"id": rid, "name": r["name"], **metric_cols(r)}
        table.append(row)
    st.dataframe(table, use_container_width=True)

st.subheader("Artifacts")
if sel:
    rid = sel[0]
    r = store.get_run(rid)
    if r:
        art = r["artifacts_dir"]
        st.write({"artifacts_dir": art})
        st.write("Files:")
        p = Path(art)
        files = sorted([str(x) for x in p.glob("**/*") if x.is_file()])
        st.write(files)

import streamlit as st

st.title("Results")
st.info("Results dashboard will list past runs and comparisons.")