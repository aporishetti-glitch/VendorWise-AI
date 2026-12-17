import pandas as pd
import streamlit as st
from database import db
from services import workflow, hindsight_service as hs, groq_service as gq

def render():
    st.title("🧠 Memory Center")
    c1, c2 = st.columns(2)
    c1.metric("Hindsight", "Connected" if hs.available() else "Not configured")
    c2.metric("Groq AI", "Connected" if gq.available() else "Not configured")
    t1, t2, t3, t4 = st.tabs(["Memory log (retain)", "Recall", "Reflect", "Patterns"])
    with t1:
        mem = db.get_memory_log()
        st.dataframe(pd.DataFrame(mem)[["created_at", "vendor", "kind", "content"]]) if mem else st.info("No memories yet. Upload an invoice or resolve an issue.")
        with st.form("note"):
            vendors = db.get_vendors()
            v = st.selectbox("Vendor", vendors, format_func=lambda x: x["name"]) if vendors else None
            note = st.text_input("Add a note (e.g. ABC prefers payment on Fridays)")
            if st.form_submit_button("Retain note") and v and note.strip():
                db.log_memory(v["id"], "note", f"{v['name']}: {note.strip()}")
                hs.retain(f"{v['name']}: {note.strip()}")
                st.success("Saved.")
    with t2:
        q = st.text_input("Recall query", "What previous invoice issues occurred with ABC Electronics?")
        if st.button("Recall"):
            out = hs.recall(q)
            st.write(out if out else "Hindsight returned nothing (or is not configured). Local memories:")
            if not out:
                for m in db.get_memory_log(limit=10):
                    st.write(f"- {m['content']}")
    with t3:
        if st.button("Reflect on recurring problems"):
            text, source = workflow.reflect()
            st.caption(f"Source: {source}")
            st.write(text)
    with t4:
        pats = workflow.patterns()
        st.dataframe(pd.DataFrame(pats)) if pats else st.info("No repeated issues yet.")
