#!/usr/bin/env python3
# Quest 1 - first tool-using AI
# The model can call one function: get_product_price()
# It looks up the price from products.json (local file).
#
# Run:  python3 agent.py "How much is the mechanical keyboard?"
# If OPENAI_API_KEY is set it uses the real OpenAI model,
# otherwise a small demo model runs so it works offline.

import json
import os
import sys
import urllib.request
from pathlib import Path

PRODUCTS_FILE = Path(__file__).with_name("products.json")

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
    function = AVAILABLE_FUNCTIONS.get(name)
    if function is None:
        return {"error": f"Unknown tool: {name}"}
    return function(**arguments)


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
