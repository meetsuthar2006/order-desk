"""Try the assistant in the terminal. Run: python chat.py"""
from agent import reply
from tools import Session

customer = input("Customer ID (C01, C02 or C03): ").strip().upper()
if customer not in ("C01", "C02", "C03"):
    raise SystemExit("Unknown customer")

session, history = Session(customer), []
print("Type your order. Type 'exit' to stop.")
while True:
    text = input("\nYou: ").strip()
    if text.lower() == "exit":
        break
    if text:
        print("\nAssistant:", reply(session, history, text))
