# My first tool-using AI

This is Quest 1 from the Nexlevr Agentic AI Developer beginner track.

The idea is simple: I ask a question like "how much is the mechanical
keyboard?", and instead of guessing, the model calls a function to
check the price from a local file.

## How to run

```
python3 agent.py "How much is the mechanical keyboard?"
```

No extra packages needed. If you set an `OPENAI_API_KEY` it uses the
real OpenAI model (see `.env.example`). Without a key, a small demo
model runs instead so you can still see how it works. Never commit
your real key to GitHub - `.env` is in `.gitignore`.

Output:

```
[1] User: How much is the mechanical keyboard?
[2] Model requests tool call: get_product_price({"product_name": "mechanical keyboard"})
[3] Tool result: {"found": true, "name": "Mechanical Keyboard", "price": 3499, "currency": "INR"}
[4] Model answer: The Mechanical Keyboard costs 3499 INR.
```

## How the tool-use loop works

1. **I define the tool.** In `agent.py` there's a `TOOLS` list that
   describes one function, `get_product_price`, and what input it
   needs (`product_name`). This is how the model knows the function
   exists.

2. **I write the actual function.** `get_product_price()` opens
   `products.json`, searches for the product, and returns the price.
   If the product isn't there, it returns the list of available
   products instead of crashing.

3. **The model asks for the tool.** When I ask about a price, the
   model doesn't know it, so it replies with a tool call request —
   basically "run get_product_price with product_name = mechanical
   keyboard". The model picks the argument from my question.

4. **My script runs it.** The model can't run code itself. My script
   takes the request, checks the function name against a small list
   of allowed functions, and runs it.

5. **Result goes back, model answers.** The price is sent back to the
   model, and now it can reply properly: "The Mechanical Keyboard
   costs 3499 INR."

Then it loops — if the model asks for another tool call, steps 3-5
repeat. I capped it at 5 rounds so it can't loop forever. For one
tool, one round is enough, but this same loop is how bigger agents
chain multiple tools together.

## Files

- `agent.py` — the main script
- `products.json` — product list with prices
