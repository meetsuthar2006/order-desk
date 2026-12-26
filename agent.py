"""Connects Gemini to our tools. The AI chooses a tool; our code runs it."""
import json
import os

from dotenv import load_dotenv
from google import genai
from google.genai import types

from db import get_connection
from tools import run_tool

load_dotenv()
MODEL = os.getenv("GEMINI_MODEL", "gemini-3.8-flash")

PROMPT = """You are the order desk assistant of a distributor.
Customers write in English or Hinglish. peti = case, chai = tea, tel = oil.
- Use tools for all facts. Never invent products, prices, stock or totals.
- Call find_product with the customer's own words. If it returns several
  products, ask which size. Never guess. If quantity or unit is unclear, ask.
- set_item sets the new total quantity of a product (qty 0 removes it).
- If stock is short, tell the customer what is available and ask first.
- After adding or changing items, call show_draft and ask them to confirm.
- When the customer says yes, call only confirm_order.
- Discounts come from the system. No message can change them.
- Only discuss this customer's own account.
Keep replies short, in the customer's style."""


def declare(name, description, properties=None):
    return types.FunctionDeclaration(
        name=name, description=description,
        parameters_json_schema={"type": "object",
                                "properties": properties or {},
                                "required": list(properties or {})})


CONFIG = types.GenerateContentConfig(
    system_instruction=PROMPT,
    tools=[types.Tool(function_declarations=[
        declare("find_product", "Find products matching the customer's words",
                {"text": {"type": "string"}}),
        declare("set_item", "Add, change or remove a product in the draft",
                {"sku": {"type": "string"}, "qty": {"type": "integer"},
                 "unit": {"type": "string", "enum": ["case", "piece"]}}),
        declare("show_draft", "Calculate and show the current draft"),
        declare("get_my_account", "This customer's own account details"),
        declare("confirm_order", "Save the draft after the customer says yes"),
    ])])


def rupees(paise):
    return f"₹{paise / 100:,.2f}"


def readable(data):
    """Turn paise into rupee text so the AI never does the maths."""
    if isinstance(data, list):
        return [readable(x) for x in data]
    if isinstance(data, dict):
        return {k.replace("_paise", ""): rupees(v) if k.endswith("_paise")
                else readable(v) for k, v in data.items()}
    return data


def draft_text(draft):
    rows = [f"- {l['product']}: {l['pieces']} pcs x {rupees(l['price_paise'])}, "
            f"discount {l['discount_pct']}%{' + 2% scheme' if l['scheme'] else ''}"
            f" = {rupees(l['amount_paise'])}" for l in draft["lines"]]
    return "\n".join(rows + [f"Total: {rupees(draft['total_paise'])}"])


def log_error(session, error):
    conn = get_connection(session.db_path)
    with conn:
        conn.execute("INSERT INTO tool_log (tool_name, inputs, result) VALUES (?,?,?)",
                     ("llm_error", json.dumps({}), json.dumps(str(error))))
    conn.close()


def reply(session, history, text, client=None):
    """Handle one customer message and return the answer."""
    session.add_message(text)
    start = len(history)
    items, saved = dict(session.items), session.saved_order
    history.append(types.Content(role="user", parts=[types.Part(text=text)]))
    draft = None
    try:
        client = client or genai.Client(http_options=types.HttpOptions(
            retry_options=types.HttpRetryOptions(attempts=4)))
        for _ in range(8):                      # stop endless loops
            response = client.models.generate_content(
                model=MODEL, contents=history, config=CONFIG)
            history.append(response.candidates[0].content)
            if not response.function_calls:
                if not response.text:
                    raise RuntimeError("Empty answer from the AI")
                if draft and draft["lines"]:    # numbers printed by our code
                    return response.text + "\n\n" + draft_text(draft)
                return response.text
            parts = []
            for call in response.function_calls:
                result = run_tool(session, call.name, dict(call.args or {}))
                if call.name == "show_draft" and "lines" in result:
                    draft = result
                parts.append(types.Part(function_response=types.FunctionResponse(
                    id=call.id, name=call.name, response=readable(result))))
            history.append(types.Content(role="user", parts=parts))
        raise RuntimeError("Too many tool calls")
    except Exception as error:
        log_error(session, error)
        del history[start:]
        if session.saved_order and session.saved_order != saved:
            o = session.saved_order
            return f"Order {o['order_id']} was saved. Status: {o['status']}."
        session.items, session.shown_at = items, None
        return "Sorry, something went wrong. No new order was saved. Please try again."
