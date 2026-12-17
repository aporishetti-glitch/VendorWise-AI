import streamlit as st
from services import workflow

def render():
    st.title("🤖 AI Assistant")
    st.caption("Try: Who are our active vendors? | Which payments are due soon? | Which invoices have discrepancies?")
    hist = st.session_state.setdefault("chat", [])
    for role, text in hist:
        st.chat_message(role).write(text)
    q = st.chat_input("Ask about vendors or invoices...")
    if q:
        st.chat_message("user").write(q)
        with st.spinner("Thinking..."):
            ans = workflow.ask_assistant(q)
        st.chat_message("assistant").write(ans)
        hist += [("user", q), ("assistant", ans)]
