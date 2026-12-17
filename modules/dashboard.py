import pandas as pd
import streamlit as st
from database import db
from services import workflow

def render():
    st.title("📊 Dashboard")
    s = db.stats()
    cols = st.columns(5)
    for col, (label, key) in zip(cols, [("Vendors", "vendors"), ("Invoices", "invoices"), ("Pending", "pending"), ("Paid", "paid"), ("Flagged", "flagged")]):
        col.metric(label, s[key])
    st.subheader("Upcoming / overdue payments (14 days)")
    due = db.upcoming_due(14)
    if due:
        st.dataframe(pd.DataFrame(due)[["invoice_number", "vendor", "due_date", "total_amount", "status"]])
    else:
        st.info("No payments due soon.")
    invoices = db.get_invoices()
    if invoices:
        st.subheader("Invoice amount by vendor")
        st.bar_chart(pd.DataFrame(invoices).groupby("vendor")["total_amount"].sum())
    if s["vendors"] == 0:
        st.warning("Database is empty.")
    if st.button("Load demo vendors + PO-100"):
        workflow.seed_demo()
        st.success("Demo data loaded.")
        st.rerun()
