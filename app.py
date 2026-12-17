import streamlit as st
from database import db
from modules import dashboard, vendors, invoices, verification, assistant, memory, reports

st.set_page_config(page_title="VendorWise AI", page_icon="🧾", layout="wide")
db.init_db()

PAGES = {
    "📊 Dashboard": dashboard, "🏢 Vendors": vendors, "🧾 Invoices": invoices,
    "✅ Verification": verification, "🤖 AI Assistant": assistant,
    "🧠 Memory Center": memory, "📑 Reports": reports,
}
st.sidebar.title("VENDORWISE AI")
st.sidebar.caption("An AI That Remembers Every Vendor and Learns From Every Invoice.")
PAGES[st.sidebar.radio("Navigate", list(PAGES))].render()
