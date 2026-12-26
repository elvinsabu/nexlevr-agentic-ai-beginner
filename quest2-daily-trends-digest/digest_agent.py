# Quest 2 - Daily trends digest agent
# Reads 5 tech RSS feeds and writes a daily 5-bullet digest.
# Each bullet has the headline, a short summary, the source link,
# and one post idea a tech brand could use.
#
# Run:  python3 digest_agent.py
# Output is printed and also saved to output/digest-<date>.md
# If OPENAI_API_KEY is set, the model writes the summaries and post
# ideas. Without a key it uses the feed's own summary text, so it
# still works offline-ish (only the feeds need internet).

import json
import os
import re
import sys
import urllib.request
import xml.etree.ElementTree as ET
from datetime import date
from html import unescape
from pathlib import Path

# 5 tech news sources
FEEDS = [
    ("TechCrunch", "https://techcrunch.com/feed/"),
    ("The Verge", "https://www.theverge.com/rss/index.xml"),
    ("Ars Technica", "https://feeds.arstechnica.com/arstechnica/index"),
    ("Wired", "https://www.wired.com/feed/rss"),
    ("Hacker News", "https://hnrss.org/frontpage"),
]

HEADERS = {"User-Agent": "Mozilla/5.0 (digest-agent; +https://github.com/elvinsabu)"}


def clean(text):
    # feed summaries often contain html tags, strip them out
    text = re.sub(r"<[^>]+>", " ", text or "")
    return re.sub(r"\s+", " ", unescape(text)).strip()


def fetch_feed(name, url):
    """Download one RSS/Atom feed and return its items as dicts."""
    req = urllib.request.Request(url, headers=HEADERS)
    with urllib.request.urlopen(req, timeout=20) as res:
        root = ET.fromstring(res.read())

    items = []
    # RSS format: channel/item ; Atom format: entry (with namespace)
    for node in root.iter():
        tag = node.tag.split("}")[-1]
        if tag not in ("item", "entry"):
            continue
        item = {"source": name, "title": "", "link": "", "summary": ""}
        for child in node:
            ctag = child.tag.split("}")[-1]
            if ctag == "title":
                item["title"] = clean(child.text)
            elif ctag == "link":
                item["link"] = child.text or child.get("href", "")
            elif ctag in ("description", "summary", "content"):
                if not item["summary"]:
                    item["summary"] = clean(child.text)
        if item["title"] and item["link"]:
            items.append(item)
    return items


def short_summary(text, limit=180):
    if len(text) <= limit:
        return text
    return text[:limit].rsplit(" ", 1)[0] + "..."


def post_idea(item):
    # simple idea generator based on keywords in the headline.
    # with an API key the model writes better ones (see below).
    title = item["title"].lower()
    if "ai" in title or "artificial intelligence" in title:
        return "Post idea: ask followers how AI is changing their daily work, with this story as the hook."
    if "apple" in title or "iphone" in title:
        return "Post idea: quick poll - are followers upgrading this year or waiting?"
    if "google" in title or "android" in title:
        return "Post idea: share one tip related to this update that followers can try today."
    if "security" in title or "hacked" in title or "breach" in title:
        return "Post idea: a short safety checklist post based on this news."
    if "startup" in title or "funding" in title or "raises" in title:
        return "Post idea: 'what this means for small teams' explainer carousel."
    fallbacks = [
        "Post idea: share your take on this and ask followers if they agree.",
        "Post idea: turn this into a simple '3 things to know' carousel.",
        "Post idea: repost with a one-line opinion and a question for comments.",
        "Post idea: compare this with how things were a year ago - then vs now post.",
        "Post idea: make a short reel explaining this in 30 seconds.",
    ]
    return fallbacks[sum(item["title"].encode()) % len(fallbacks)]


def model_digest(items, api_key):
    """Optional: let the model write the 5 bullets instead."""
    prompt = (
        "You write a daily tech trends digest for a brand's social team. "
        "From these 5 stories, write exactly 5 bullets. Each bullet: "
        "headline in bold, one-line summary, the source link, and a "
        "'Post idea:' line. Keep it short.\n\n"
        + json.dumps(items, indent=1)
    )
    body = json.dumps({
        "model": os.environ.get("OPENAI_MODEL", "gpt-4o-mini"),
        "messages": [{"role": "user", "content": prompt}],
    }).encode()
    req = urllib.request.Request(
        "https://api.openai.com/v1/chat/completions", data=body,
        headers={"Content-Type": "application/json",
                 "Authorization": f"Bearer {api_key}"})
    with urllib.request.urlopen(req, timeout=60) as res:
        return json.loads(res.read())["choices"][0]["message"]["content"]


def main():
    print("Reading 5 tech feeds...")
    picked = []
    for name, url in FEEDS:
        try:
            items = fetch_feed(name, url)
            if items:
                picked.append(items[0])  # top story from each source
                print(f"  {name}: ok ({len(items)} stories)")
            else:
                print(f"  {name}: no stories found")
        except Exception as e:
            print(f"  {name}: failed ({e})")

    if not picked:
        print("Could not read any feed. Check your internet connection.")
        sys.exit(1)

    today = date.today().isoformat()
    lines = [f"# Daily Tech Trends Digest - {today}", ""]

    api_key = os.environ.get("OPENAI_API_KEY")
    if api_key:
        lines.append(model_digest(picked, api_key))
    else:
        for i, item in enumerate(picked[:5], 1):
            summary = short_summary(item["summary"]) or "See the full story at the link."
            lines.append(f"{i}. **{item['title']}** ({item['source']})")
            lines.append(f"   {summary}")
            lines.append(f"   Source: {item['link']}")
            lines.append(f"   {post_idea(item)}")
            lines.append("")

    digest = "\n".join(lines)
    out_dir = Path(__file__).with_name("output")
    out_dir.mkdir(exist_ok=True)
    out_file = out_dir / f"digest-{today}.md"
    out_file.write_text(digest)

    print("\n" + digest)
    print(f"Saved to {out_file}")


if __name__ == "__main__":
    main()
