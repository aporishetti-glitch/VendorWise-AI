import streamlit as st
from database import db
from services import invoice_service, workflow

def show_result(res):
    if not res["saved"]:
        st.error("Invoice NOT saved. Fix these problems first:")
        for f in res["findings"]:
            st.write(f"**{f['type']}**: {f['message']}  \n_Checked: {f['evidence']}_")
            if f["type"] == "Unknown Vendor":
                st.info("Add this vendor in the Vendors page, then submit again.")
        return
    st.success(f"Invoice saved (ID {res['invoice_id']}).")
    for f in res["findings"]:
        (st.error if f["severity"] == "error" else st.warning)(f"{f['type']}: {f['message']}  (Checked: {f['evidence']})")
    if res["past"]:
        st.info("🧠 Memory: similar issue happened before.\n\n" + "\n\n".join(res["past"]))
    if res["hindsight"]:
        st.caption("Hindsight recall: " + res["hindsight"][:600])
    st.markdown("**Explanation**")
    st.write(res["explanation"])

def render():
    st.title("🧾 Invoice Upload")
    ss = st.session_state
    up = st.file_uploader("Upload invoice PDF (text-based)", type=["pdf"])
    if up is not None and ss.get("draft_file") != up.name:
        try:
            text = invoice_service.extract_text_from_pdf(up)
            ss["draft"], ss["raw"] = invoice_service.parse_invoice_text(text), text
        except Exception as e:
            st.error(f"Could not read this PDF: {e}")
            ss["draft"], ss["raw"] = {}, ""
        ss["draft_file"] = up.name
    d, tag = ss.get("draft", {}), ss.get("draft_file", "manual")
    if ss.get("raw"):
        with st.expander("Extracted text"):
            st.text(ss["raw"])
    st.caption("Check the extracted details, correct them if needed, then submit.")
    with st.form("invoice_form"):
        c1, c2 = st.columns(2)
        number = c1.text_input("Invoice number", d.get("invoice_number") or "", key=f"n_{tag}")
        vendor = c2.text_input("Vendor name", d.get("vendor_name") or "", key=f"v_{tag}")
        idate = c1.text_input("Invoice date (YYYY-MM-DD)", d.get("invoice_date") or "", key=f"d_{tag}")
        due = c2.text_input("Due date (blank = auto)", d.get("due_date") or "", key=f"u_{tag}")
        total = c1.number_input("Total amount", 0.0, value=float(d.get("total_amount") or 0.0), key=f"t_{tag}")
        tax = c2.number_input("Tax amount", 0.0, value=float(d.get("tax_amount") or 0.0), key=f"x_{tag}")
        po = st.text_input("PO number", d.get("po_number") or "", key=f"p_{tag}")
        go = st.form_submit_button("Verify and save")
    if go:
        data = {"invoice_number": number.strip(), "vendor_name": vendor.strip(), "invoice_date": idate.strip(),
                "due_date": due.strip() or None, "total_amount": total or None, "tax_amount": tax, "po_number": po.strip() or None}
        with st.spinner("Verifying..."):
            show_result(workflow.process_invoice(data))
