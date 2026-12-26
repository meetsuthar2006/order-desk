"""Customer chat screen. Run: streamlit run app.py"""
import streamlit as st

from agent import draft_text, reply
from tools import Session, build_lines

CUSTOMERS = {"C01": "Mehta Traders", "C02": "Patel Kirana", "C03": "Royal Stores"}

st.title("Order desk")
customer = st.sidebar.selectbox("Customer", CUSTOMERS, format_func=CUSTOMERS.get)

# A new customer gets a fresh chat and draft
state = st.session_state
if state.get("customer") != customer or st.sidebar.button("New chat"):
    state.customer = customer
    state.session = Session(customer)
    state.history = []      # for the AI
    state.shown = []        # for the screen

for role, text in state.shown:
    st.chat_message(role).markdown(text)

if text := st.chat_input("Type your order"):
    st.chat_message("user").markdown(text)
    with st.spinner("Working..."):
        answer = reply(state.session, state.history, text)
    answer = answer.replace("\nTotal:", "\n\nTotal:")
    st.chat_message("assistant").markdown(answer)
    state.shown += [("user", text), ("assistant", answer)]

session = state.session
if session.items and not session.saved_order:
    lines = build_lines(session)
    total = sum(l["amount_paise"] for l in lines)
    st.sidebar.subheader("Draft (not saved)")
    st.sidebar.markdown(draft_text({"lines": lines, "total_paise": total})
                        .replace("\nTotal:", "\n\nTotal:"))
