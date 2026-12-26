# Agentic AI Beginner Task — One Tool Call

A simple script where an AI model can call one function:
`get_product_price`, which looks up a product's price in a local file
(`products.json`).

Built for the Nexlevr Agentic AI Developer beginner track, Quest 1:
*"Build a simple script where an AI model can call one function (for
example, look up a product's price in a local file). Explain each step
of the tool-use loop in your README."*

## How to run

No packages to install — Python 3.10+ standard library only.

```bash
python3 agent.py "How much is the mechanical keyboard?"
```

With no API key, a small built-in demo model runs the loop offline so
you can see every step. To use a real model instead:

```bash
OPENAI_API_KEY=sk-... python3 agent.py "Price of a usb-c hub?"
# optional: OPENAI_MODEL=gpt-4o-mini (this is the default)
```

Example output (demo mode):

```
(No OPENAI_API_KEY set - running the built-in demo model.)

[1] User: How much is the mechanical keyboard?
[2] Model requests tool call: get_product_price({"product_name": "mechanical keyboard"})
[3] Tool result: {"found": true, "name": "Mechanical Keyboard", "price": 3499, "currency": "INR"}
[4] Model answer: The Mechanical Keyboard costs 3499 INR.
```

## The tool-use loop, step by step

An "agent" is a model plus tools plus a loop. The model itself cannot
read files or run code — it can only *ask* for a function to be run.
The script around it does the actual work. One full turn looks like
this:

### Step 1 — Define the tool

Before the conversation starts, the script describes the available
function to the model as a JSON schema (`TOOLS` in `agent.py`): its
name (`get_product_price`), what it does, and the arguments it takes
(`product_name`, a string). This description is how the model knows
the tool exists and when it might be useful.

### Step 2 — Implement the function

`get_product_price()` is ordinary Python. It opens the local
`products.json` catalogue, finds the product (exact match first, then
a partial match so "keyboard" still works), and returns the name,
price and currency as a dictionary. If the product is missing it
returns `{"found": false, ...}` plus the list of available products —
errors come back as data, so the model can explain them instead of
crashing.

A registry (`AVAILABLE_FUNCTIONS`) maps tool names to real functions.
The script only ever runs functions in this registry, never arbitrary
code suggested by the model. That boundary is what makes tool use safe.

### Step 3 — The model requests a tool call

The user's question and the tool schema go to the model. Instead of
answering directly (it doesn't know the price), the model replies
with a structured tool-call request: the function name and the
arguments it chose, e.g.
`get_product_price({"product_name": "mechanical keyboard"})`.
Choosing the arguments from natural language is the model's job.

### Step 4 — The script executes the function

The script reads the request, looks the name up in the registry, and
calls the real Python function with those arguments. The result —
`{"found": true, "name": "Mechanical Keyboard", "price": 3499, ...}` —
is printed so you can see exactly what the tool returned.

### Step 5 — The result goes back to the model

The tool result is appended to the conversation as a `tool` message
tied to the call's ID, and sent to the model again. Now the model has
the fact it was missing, so it writes the final natural-language
answer: *"The Mechanical Keyboard costs 3499 INR."*

### The loop

Steps 3–5 repeat: each model reply is either another tool-call
request (run it, send the result back) or a final text answer (stop).
A safety cap of 5 rounds guarantees the loop always terminates. With
one tool, one round is normally enough, but the same loop scales to
many tools and multi-step tasks — that repetition is what makes it
"agentic" rather than a single API call.

## Files

| File | Purpose |
| --- | --- |
| `agent.py` | The agent: tool schema, function, demo model, real-model mode, and the loop |
| `products.json` | Local product catalogue the tool reads |
| `README.md` | This explanation |

## Notes

- Demo mode exists so the project runs anywhere with zero setup; the
  tool-call shape it emits is the same one a real model returns, so
  the loop code is identical in both modes.
- In real mode the script talks to the OpenAI Chat Completions API
  using only `urllib` from the standard library.
