# Order desk assistant

Turns English and Hinglish chat messages into sales orders.

## Setup (Windows, Python 3.10 or newer)

    git clone <https://github.com/meetsuthar2006/order-desk.git>
    cd order-desk
    python -m venv .venv
    .venv\Scripts\activate
    pip install -r requirements.txt
    copy .env.example .env      (then add your Gemini API key to .env)
    python seed.py
    streamlit run app.py

On Mac or Linux use `source .venv/bin/activate` and `cp .env.example .env`.

Run the tests (no API key needed): `pytest`

## How it works
The LLM reads the message and picks a tool. Python code finds products, calculates
prices, applies stock and credit rules and saves to SQLite. Tool calls are logged.
Waiting orders are approved or rejected on the approvals page.

## LLM choice
Gemini (model:gemini-3.5-flash-lite): it has a free tier and supports tool calling.

## What does not work yet
- A size said anywhere in the chat counts, even if it was said for another product.
- Confirmation accepts only short replies such as "yes", "haan" or "confirm".
- The chat is lost when the page is refreshed.
- The approval page has no login.

## Use of AI tools
I used Claude to plan the project and write much of the code, tests and this README.

## Next steps
- Track the size separately for each product.
- Add a staff login.
