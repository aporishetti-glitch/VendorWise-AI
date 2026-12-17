import pandas as pd
import streamlit as st
from database import db
from services import workflow

def render():
    st.title("✅ Verification & Resolution")
    issues = db.get_issues_full(only_open=True)
    st.subheader("Open issues")
    if not issues:
        st.success("No open issues.")
    else:
        st.dataframe(pd.DataFrame(issues)[["id", "vendor", "invoice_number", "issue_type", "description"]])
        issue = st.selectbox("Select issue to resolve", issues, format_func=lambda i: f"#{i['id']} {i['vendor']} - {i['issue_type']}")
        st.write(issue["description"])
        past = workflow.past_resolutions(issue["vendor_id"], {issue["issue_type"]})
        if past:
            st.info("🧠 Suggested from memory (previous resolution):\n\n" + "\n\n".join(past))
        with st.form("resolve"):
            text = st.text_area("Resolution note (what did you verify?)")
            if st.form_submit_button("Record resolution"):
                if not text.strip():
                    st.error("Please write a resolution.")
                else:
                    workflow.resolve_issue(issue["id"], text.strip())
                    st.success("Resolution saved and remembered.")
                    st.rerun()
    st.subheader("Payment approval (accountant only)")
    ready = [i for i in db.get_invoices() if i["status"] == "Pending"]
    if ready:
        inv = st.selectbox("Pending invoice", ready, format_func=lambda i: f"{i['invoice_number']} - {i['vendor']} - Rs.{i['total_amount']:,.0f}")
        if st.button("Approve and mark as Paid"):
            db.mark_paid(inv["id"])
            st.success("Marked as paid.")
            st.rerun()
    else:
        st.info("No pending invoices.")
