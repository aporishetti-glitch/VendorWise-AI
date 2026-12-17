import pandas as pd
import streamlit as st
from database import db
from services import workflow

def _df(rows):
    return pd.DataFrame(rows)

def build(name):
    inv, issues = _df(db.get_invoices()), _df(db.get_issues_full())
    if name == "Monthly Invoice Report":
        if inv.empty: return inv
        inv["month"] = inv["invoice_date"].astype(str).str[:7]
        return inv.groupby("month").agg(invoices=("id", "count"), total=("total_amount", "sum"), tax=("tax_amount", "sum")).reset_index()
    if name == "Vendor Performance Report":
        if inv.empty: return inv
        out = inv.groupby("vendor").agg(invoices=("id", "count"), total=("total_amount", "sum"), flagged=("status", lambda s: (s == "Flagged").sum())).reset_index()
        out["issues"] = out["vendor"].map(issues.groupby("vendor").size() if not issues.empty else {}).fillna(0).astype(int)
        return out
    if name == "Pending Payment Report":
        return inv[inv["status"].isin(["Pending", "Flagged"])][["invoice_number", "vendor", "due_date", "total_amount", "status"]] if not inv.empty else inv
    if name == "Invoice Discrepancy Report":
        return issues
    return _df(workflow.patterns())

def render():
    st.title("📑 Reports")
    name = st.selectbox("Report", ["Monthly Invoice Report", "Vendor Performance Report", "Pending Payment Report",
                                    "Invoice Discrepancy Report", "AI Memory Insights Report"])
    df = build(name)
    if df.empty:
        st.info("No data for this report yet.")
    else:
        st.dataframe(df)
        st.download_button("Download CSV", df.to_csv(index=False), file_name=name.replace(" ", "_") + ".csv")
