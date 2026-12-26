"""Staff screen for orders that are waiting."""
import streamlit as st

from staff import decide, waiting_orders

st.title("Orders waiting for approval")

if "note" in st.session_state:
    worked, message = st.session_state.pop("note")
    (st.success if worked else st.error)(message)

orders = waiting_orders()
if not orders:
    st.info("No orders are waiting.")

for o in orders:
    with st.container(border=True):
        st.subheader(f"Order {o['id']}: {o['customer']}")
        st.write(f"**{o['status']}**: {o['reason']}")
        for l in o["lines"]:
            st.write(f"{l['name']}: {l['pieces']} pcs, ₹{l['amount_paise'] / 100:,.2f}")
        st.write(f"**Total: ₹{o['total_paise'] / 100:,.2f}**")
        yes, no = st.columns(2)
        if yes.button("Approve", key=f"yes{o['id']}"):
            st.session_state.note = decide(o["id"], True)
            st.rerun()
        if no.button("Reject", key=f"no{o['id']}"):
            st.session_state.note = decide(o["id"], False)
            st.rerun()
