# Quest 2 - Daily trends digest agent

This is Quest 2 from the Nexlevr Agentic AI Developer beginner track:
build an agent that reads 5 RSS feeds for one industry and writes a
daily 5-bullet digest with post ideas a brand could use.

I picked **tech**. The 5 sources are TechCrunch, The Verge, Ars
Technica, Wired and Hacker News.

## How to run

```
python3 digest_agent.py
```

It prints the digest and also saves it to `output/digest-<date>.md`.
Run it every morning and you get that day's digest. A sample output
from 26 Dec 2026 is in the `output` folder.

No extra packages needed, only Python's standard library. If you set
an `OPENAI_API_KEY`, the model writes the summaries and post ideas.
Without a key, it uses the summary text from the feeds and simple
keyword-based post ideas, so it still runs.

## How it works

1. **Fetch** - downloads each RSS feed and parses the XML. It handles
   both RSS and Atom formats since feeds are not all the same.
2. **Pick** - takes the top story from each of the 5 sources, so the
   digest always has 5 different viewpoints instead of 5 stories from
   one site.
3. **Clean** - feed summaries contain HTML tags, so it strips them
   and shortens the text to one or two lines.
4. **Write** - builds the 5 bullets: headline, summary, source link,
   and one post idea (poll, carousel, reel, explainer, etc. based on
   the topic).
5. **Save** - writes the digest to a dated markdown file so there's a
   record for every day.

If one feed is down, it skips that source and continues with the
rest instead of crashing.

## Files

- `digest_agent.py` - the agent
- `output/` - sample daily digest
