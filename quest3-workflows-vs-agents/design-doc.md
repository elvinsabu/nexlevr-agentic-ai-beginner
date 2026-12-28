# Workflows vs Agents - when simple automation is better

This is Quest 3 from the Nexlevr Agentic AI Developer beginner track.

After building a tool-using agent (Quest 1) and a digest agent
(Quest 2), my main learning is this: not everything needs an agent.
Sometimes a fixed workflow - the same steps, in the same order,
every time - is the better choice.

Quick difference:

- **Workflow:** I decide the steps in advance. The program just
  follows them. Same input, same output, every time.
- **Agent:** the model decides the steps as it goes. It can handle
  surprises, but it can also take a wrong turn, cost more, and give
  a different result each run.

Here are 3 business examples.

## Example 1: Sending order confirmation emails

A small online store sends a confirmation email after every order:
order number, items, total, delivery date.

The steps never change. The data is already in the system. There is
nothing to "decide" - the email just needs the right values filled
in. A workflow does this perfectly, instantly, and free. An agent
could reword something wrongly, like the total or the delivery date,
and that creates support tickets.

**My recommendation: workflow.** When the output must be exact and
the steps are known, do not give the model freedom it does not need.

## Example 2: Daily social media digest for a brand

This is my Quest 2 agent. Every morning it reads 5 tech news feeds
and writes a 5-bullet digest with post ideas.

Here the input changes every day and someone has to judge which
stories matter and what a brand could post about them. That judging
is the whole job. A fixed workflow could copy headlines, but it
cannot decide "this story is a good poll idea" - that needs reading
and understanding, which is what the model is good at. And if one
bullet is weak, nothing breaks; a human still picks what to post.

**My recommendation: agent.** When the input is messy, changes
daily, and the output is a draft a human reviews, the agent's
flexibility is worth it.

## Example 3: Customer support replies

A business gets support messages all day: "where is my order?",
"how do I return this?", and sometimes a long complaint with three
problems mixed together.

This one is mixed. Common questions have fixed answers - order
status comes from a database, return steps are always the same.
Those should be a workflow, so answers stay correct and consistent.
But a messy complaint needs reading, understanding the actual
problem, and drafting a reply in the right tone. An agent can draft
that, and a human approves before sending.

**My recommendation: both.** Workflow for the known, repeatable
questions. Agent only for drafting replies to unusual messages, with
a human checking before anything is sent.

## My simple rule

Before building an agent, I now ask three questions:

1. Are the steps the same every time? If yes, workflow.
2. Must the output be exact, like money, dates or legal text? If
   yes, workflow, or an agent with a human checking.
3. Does the task need judgement on changing, messy input, and is a
   draft good enough? If yes, agent.

Agents are powerful, but they cost more, run slower, and can make
new mistakes. A workflow is boring, and boring is good when the job
is already understood. I would start with a workflow, and only move
to an agent when the workflow keeps failing because the real world
does not fit fixed steps.
