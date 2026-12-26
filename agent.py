#!/usr/bin/env python3
"""
A minimal agentic AI script: a model that can call one function.

The model is given a single tool, `get_product_price`, which looks a
product up in a local JSON file (products.json). The script runs the
full tool-use loop:

    user question -> model requests a tool call -> script runs the
    function -> tool result goes back to the model -> model answers.

Two modes:
  * Real model: if OPENAI_API_KEY is set, the script calls the OpenAI
    Chat Completions API with tool calling (stdlib only, no packages).
  * Demo model: with no API key, a tiny built-in stand-in "model"
    emits the same tool-call shape, so the loop runs offline and the
    mechanics are easy to follow.

Usage:
    python3 agent.py "How much is the mechanical keyboard?"
    OPENAI_API_KEY=sk-... python3 agent.py "Price of a usb-c hub?"
"""

import json
import os
import sys
import urllib.request
from pathlib import Path

PRODUCTS_FILE = Path(__file__).with_name("products.json")

# ---------------------------------------------------------------------------
# Step 1: Define the tool.
# The schema tells the model what the function is called, what it does,
# and what arguments it needs. The model never runs code itself; it only
# *requests* a call with arguments matching this schema.
# ---------------------------------------------------------------------------
TOOLS = [
    {
        "type": "function",
        "function": {
            "name": "get_product_price",
            "description": "Look up the price of a product in the local product catalogue.",
            "parameters": {
                "type": "object",
                "properties": {
                    "product_name": {
                        "type": "string",
                        "description": "The name of the product to look up, e.g. 'wireless mouse'.",
                    }
                },
                "required": ["product_name"],
            },
        },
    }
]


# ---------------------------------------------------------------------------
# Step 2: Implement the function the tool points to.
# This is ordinary Python. It reads the local file and returns a result
# the model can use. Errors are returned as data, not raised, so the
# model can explain them to the user.
# ---------------------------------------------------------------------------
def get_product_price(product_name: str) -> dict:
    catalogue = json.loads(PRODUCTS_FILE.read_text())
    key = product_name.strip().lower()
    if key in catalogue:
        return {"found": True, **catalogue[key]}
    # Fall back to a partial match so "keyboard" finds "mechanical keyboard".
    for name, item in catalogue.items():
        if key in name or name in key:
            return {"found": True, **item}
    return {"found": False, "product_name": product_name,
            "available": sorted(catalogue)}


# Registry mapping tool names to the real functions. The script only ever
# runs functions listed here, never arbitrary code from the model.
AVAILABLE_FUNCTIONS = {"get_product_price": get_product_price}


def run_tool_call(name: str, arguments: dict) -> dict:
    """Step 4 helper: execute one tool call the model requested."""
    function = AVAILABLE_FUNCTIONS.get(name)
    if function is None:
        return {"error": f"Unknown tool: {name}"}
    return function(**arguments)


# ---------------------------------------------------------------------------
# Demo model: a stand-in used when no API key is configured. It produces
# exactly the same kind of tool-call request a real model would, so the
# loop below is identical in both modes.
# ---------------------------------------------------------------------------
def demo_model_tool_call(question: str) -> dict | None:
    catalogue = json.loads(PRODUCTS_FILE.read_text())
    lowered = question.lower()
    for name in catalogue:
        if name in lowered:
            return {"name": "get_product_price",
                    "arguments": {"product_name": name}}
    return None


def demo_model_answer(question: str, tool_result: dict | None) -> str:
    if tool_result is None:
        return "I can only look up product prices. Try asking about a product."
    if tool_result.get("found"):
        return (f"The {tool_result['name']} costs "
                f"{tool_result['price']} {tool_result['currency']}.")
    available = ", ".join(tool_result["available"])
    return (f"I couldn't find '{tool_result['product_name']}'. "
            f"Available products: {available}.")


def run_demo(question: str) -> str:
    print(f"[1] User: {question}")
    # Step 3: the model decides it needs the tool and requests a call.
    tool_call = demo_model_tool_call(question)
    if tool_call is None:
        answer = demo_model_answer(question, None)
        print(f"[5] Model answer: {answer}")
        return answer
    print(f"[2] Model requests tool call: {tool_call['name']}"
          f"({json.dumps(tool_call['arguments'])})")
    # Step 4: the script (not the model) executes the function.
    result = run_tool_call(tool_call["name"], tool_call["arguments"])
    print(f"[3] Tool result: {json.dumps(result)}")
    # Step 5: the result goes back to the model, which writes the answer.
    answer = demo_model_answer(question, result)
    print(f"[4] Model answer: {answer}")
    return answer


# ---------------------------------------------------------------------------
# Real model: OpenAI Chat Completions with tool calling.
# ---------------------------------------------------------------------------
def call_openai(messages: list, api_key: str) -> dict:
    body = json.dumps({
        "model": os.environ.get("OPENAI_MODEL", "gpt-4o-mini"),
        "messages": messages,
        "tools": TOOLS,
    }).encode()
    request = urllib.request.Request(
        "https://api.openai.com/v1/chat/completions",
        data=body,
        headers={"Content-Type": "application/json",
                 "Authorization": f"Bearer {api_key}"},
    )
    with urllib.request.urlopen(request) as response:
        return json.loads(response.read())["choices"][0]["message"]


def run_real(question: str, api_key: str) -> str:
    print(f"[1] User: {question}")
    messages = [
        {"role": "system",
         "content": "You are a helpful shop assistant. Use the "
                    "get_product_price tool whenever a price is asked."},
        {"role": "user", "content": question},
    ]
    # The loop: keep going until the model replies with plain text
    # instead of another tool call.
    for _ in range(5):  # safety cap so the loop always terminates
        message = call_openai(messages, api_key)
        tool_calls = message.get("tool_calls")
        if not tool_calls:
            print(f"Model answer: {message['content']}")
            return message["content"]
        # Step 3: model requested one or more tool calls.
        messages.append(message)
        for call in tool_calls:
            name = call["function"]["name"]
            arguments = json.loads(call["function"]["arguments"])
            print(f"[2] Model requests tool call: {name}({json.dumps(arguments)})")
            # Step 4: execute locally, then Step 5: send the result back
            # as a "tool" message tied to the call's id.
            result = run_tool_call(name, arguments)
            print(f"[3] Tool result: {json.dumps(result)}")
            messages.append({
                "role": "tool",
                "tool_call_id": call["id"],
                "content": json.dumps(result),
            })
    raise RuntimeError("Tool-use loop did not finish within 5 rounds.")


def main() -> None:
    question = " ".join(sys.argv[1:]) or "How much is the mechanical keyboard?"
    api_key = os.environ.get("OPENAI_API_KEY")
    if api_key:
        run_real(question, api_key)
    else:
        print("(No OPENAI_API_KEY set - running the built-in demo model.)\n")
        run_demo(question)


if __name__ == "__main__":
    main()
