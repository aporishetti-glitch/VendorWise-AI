import pandas as pd
import streamlit as st
from database import db

def _pick(label, key):
    vendors = db.get_vendors()
    if not vendors:
        st.info("No vendors yet.")
        return None
    return st.selectbox(label, vendors, format_func=lambda v: f"{v['name']} ({v['vendor_code'] or '-'})", key=key)

def render():
    st.title("🏢 Vendor Management")
    t1, t2, t3, t4 = st.tabs(["All / Search", "Add", "Edit / Delete", "History"])
    with t1:
        q = st.text_input("Search by name or code")
        rows = db.search_vendors(q) if q else db.get_vendors()
        if rows:
            st.dataframe(pd.DataFrame(rows))
        else:
            st.info("No vendors found.")
    with t2:
        with st.form("add_vendor", clear_on_submit=True):
            name = st.text_input("Vendor name *")
            code = st.text_input("Vendor ID")
            email = st.text_input("Email")
            phone = st.text_input("Phone")
            terms = st.number_input("Payment terms (days)", 0, 365, 30)
            addr = st.text_input("Address")
            if st.form_submit_button("Add vendor"):
                if not name.strip():
                    st.error("Vendor name is required.")
                else:
                    try:
                        db.add_vendor(name.strip(), code, email, phone, int(terms), addr)
                        st.success(f"Vendor '{name}' added.")
                    except Exception as e:
                        st.error("This vendor already exists." if "UNIQUE" in str(e) else str(e))
    with t3:
        v = _pick("Select vendor", "edit_pick")
        if v:
            with st.form("edit_vendor"):
                email = st.text_input("Email", v["email"] or "")
                phone = st.text_input("Phone", v["phone"] or "")
                terms = st.number_input("Payment terms (days)", 0, 365, int(v["payment_terms_days"] or 30))
                addr = st.text_input("Address", v["address"] or "")
                if st.form_submit_button("Save changes"):
                    db.update_vendor(v["id"], email=email, phone=phone, payment_terms_days=int(terms), address=addr)
                    st.success("Updated.")
            if st.button("Delete this vendor"):
                db.delete_vendor(v["id"])
                st.success("Deleted.")
                st.rerun()
    with t4:
        v = _pick("Vendor history", "hist_pick")
        if v:
            st.subheader("Invoices")
            inv = db.get_invoices(v["id"])
            st.dataframe(pd.DataFrame(inv)) if inv else st.info("No invoices.")
            st.subheader("Issues and resolutions")
            iss = db.get_issues(vendor_id=v["id"])
            st.dataframe(pd.DataFrame(iss)) if iss else st.info("No issues.")
            st.subheader("Memory log")
            mem = db.get_memory_log(v["id"])
            st.dataframe(pd.DataFrame(mem)[["kind", "content", "created_at"]]) if mem else st.info("No memories yet.")
