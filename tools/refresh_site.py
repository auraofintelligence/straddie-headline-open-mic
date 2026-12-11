#!/usr/bin/env python3
"""Render the reviewed Straddie bill. Never fetches or publishes raw feed items."""
from __future__ import annotations

import argparse
import json
import re
from collections import defaultdict
from datetime import date
from html import escape
from pathlib import Path
from urllib.parse import urlparse

ROOT = Path(__file__).resolve().parents[1]
APPROVED = ROOT / "data/editorial.json"
NAV = [
    ("index.html", "The bill"), ("headlines.html", "The clippings"),
    ("open-mic.html", "Host a round"), ("archive.html", "Archive"),
    ("sources.html", "Editorial desk"),
]
# Secondary guard, not a classifier. A real review is still mandatory.
HARM = re.compile(
    r"\b(?:fatal\w*|die[ds]?|dying|death\w*|dead|kill\w*|murder\w*|"
    r"drown\w*|hit[ -]*(?:and[ -]*)?run|crash\w*|injur\w*|"
    r"miss(?:ing|ed) (?:child|person|people)|abus\w*|assault\w*|"
    r"suicid\w*|hostage\w*|shoot\w*|terror\w*|kidnap\w*|"
    r"explosion\w*|victims?|evacuat\w*|hospital\w*|traged\w*|"
    r"war\b|flood\w*|disaster\w*|man[ -]?eating|tortur\w*)\b", re.I
)
REQUIRED = {"id", "title", "url", "source", "published", "edition", "category", "prompt"}
CATEGORIES = ("Food", "Nature", "Words", "Small mysteries", "Local life")

def esc(value):
    return escape(str(value), quote=True)

def day(value):
    return date.fromisoformat(value[:10]).strftime("%d %b %Y").lstrip("0")

def validate(rows):
    if not isinstance(rows, list):
        raise ValueError("The editorial file must contain a list")
    seen = set()
    for row in rows:
        if not isinstance(row, dict) or set(row) != REQUIRED:
            raise ValueError("Invalid editorial fields")
        if any(not isinstance(value, str) or not value.strip() for value in row.values()):
            raise ValueError("Editorial fields must be non-empty strings")
        if not re.fullmatch(r"[a-z0-9-]+", row["id"]) or row["id"] in seen:
            raise ValueError("Duplicate or invalid clipping ID")
        seen.add(row["id"])
        url = urlparse(row["url"])
        if url.scheme != "https" or not url.hostname or url.username or url.password or any(c.isspace() for c in row["url"]):
            raise ValueError(f"Unsafe source URL: {row['id']}")
        date.fromisoformat(row["edition"])
        day(row["published"])
        if row["category"] not in CATEGORIES:
            raise ValueError(f"Unknown category: {row['id']}")
        if HARM.search(row["title"]) or HARM.search(row["prompt"]):
            raise ValueError(f"Editorial guard held clipping: {row['id']}")
    return sorted(rows, key=lambda row: row["edition"], reverse=True)

def shell(path, title, description, body):
    nav = "".join(f'<a href="{p}"{" aria-current=\u0022page\u0022" if p == path else ""}>{label}</a>' for p, label in NAV)
    return f"""<!doctype html>
<html lang="en-AU"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{esc(title)} | Straddie Headline Open Mic</title><meta name="description" content="{esc(description)}">
<link rel="icon" href="assets/img/favicon.svg" type="image/svg+xml"><link rel="stylesheet" href="assets/css/site.css?v=2">
<script src="assets/js/site.js?v=2" defer></script></head>
<body><a class="skip" href="#main">Skip to content</a>
<header class="top"><div class="wrap bar"><a class="brand" href="index.html"><span aria-hidden="true">◉</span> Straddie Headline Open Mic</a><nav aria-label="Main navigation">{nav}</nav></div></header>
<main id="main">{body}</main>
<footer><div class="wrap footer"><p><strong>Straddie Headline Open Mic</strong><br>Odd news. Good company. No event booked.</p><div><a href="sources.html">Editorial rules</a> <a href="site-map.html">Site map</a></div></div></footer></body></html>
"""

def mast(kicker, title, intro):
    return f'<section class="wrap mast"><p class="eyebrow">{kicker}</p><h1>{title}</h1><p class="lede">{intro}</p></section>'

def clipping(row, tag="h3"):
    title, source, category = [esc(row[k]) for k in ("title", "source", "category")]
    query = esc(" ".join(row[k] for k in ("title", "source", "category", "prompt")))
    return f"""<article class="clipping" data-clipping data-category="{category}" data-query="{query}">
<span class="category">{category}</span><{tag}>{title}</{tag}>
<p class="credit">{source} · <time datetime="{esc(row['published'][:10])}">{day(row['published'])}</time></p>
<p class="cue"><strong>Mic cue</strong> {esc(row['prompt'])}</p>
<a class="source" href="{esc(row['url'])}">Read the source <span aria-hidden="true">↗</span></a></article>"""

def home(rows):
    return f"""<section class="hero"><div class="wrap hero-grid">
<div class="hero-copy"><p class="eyebrow">Minjerribah / North Stradbroke Island</p>
<h1>Well, <em>that’s</em><br> a headline.</h1>
<p class="lede">A few odd clippings, a mic cue for each, and a game you could run before the kettle boils.</p>
<div class="actions"><a class="button" href="#bill">Read the bill</a><a class="button secondary" href="open-mic.html">Host a three-minute round</a></div></div>
<img class="poster" src="assets/img/mic-poster.svg" alt="" width="500" height="500"></div></section>
<section class="wrap section" id="bill"><div class="section-head"><div><p class="eyebrow">The latest reviewed picks</p><h2>On the bill</h2></div><a class="source" href="headlines.html">Browse all clippings ↗</a></div>
<div class="grid">{''.join(clipping(row) for row in rows[:3]) or '<p>The desk hasn’t approved any clippings yet.</p>'}</div></section>
<section class="strip"><div class="wrap strip-inner"><div><p class="eyebrow">A room game, not a booking</p><h2>Two headlines. One winner.</h2><p>Let the room pick by applause, then give someone 30 seconds to tell the story behind it.</p></div><a class="button" href="open-mic.html">Open the host card</a></div></section>"""

def listings(rows):
    categories = "".join(f'<option>{c}</option>' for c in CATEGORIES if any(r["category"] == c for r in rows))
    return mast("The editorial desk", "The clippings", "Real headlines with source links. The mic cues are ours.") + f"""
<div class="wrap section listing">
<form class="filters" id="filters" hidden><label for="search">Search headlines or sources<input id="search" type="search" placeholder="Try biscuits"></label>
<label for="category">Category<select id="category"><option value="">All categories</option>{categories}</select></label><button type="reset" class="button secondary">Clear</button></form>
<p id="results" class="credit" role="status">{len(rows)} reviewed clippings</p>
<div class="grid">{''.join(clipping(row, "h2") for row in rows) or '<p>No reviewed clippings yet.</p>'}</div>
<p id="no-results" class="empty" hidden>No clippings match. Try a different word or clear the filters.</p></div>"""

def host():
    return mast("The host card", "Give the room the mic.", "Three minutes, two made-up headlines and one 30-second improvised story. No account, recording or sign-up.") + """
<section class="wrap section host"><div class="steps" aria-label="Round instructions">
<article><span>01</span><h2>Read both</h2><p>Read the two headlines as straight as you can.</p></article>
<article><span>02</span><h2>Let the room choose</h2><p>Applause is enough. Nobody has to play.</p></article>
<article><span>03</span><h2>Give it a story</h2><p>Give a volunteer 30 seconds to make up what happened next, then back to the music.</p></article></div>
<section class="stage" aria-labelledby="pair-heading"><div class="section-head"><div><p class="eyebrow">Fictional prompts</p><h2 id="pair-heading">What’s on the card?</h2></div><button id="next-pair" class="button secondary" type="button" hidden>New pair</button></div>
<div class="pair" aria-live="polite"><p id="prompt-a">A. Local committee adjourns after someone finds the good biscuits.</p><p id="prompt-b">B. Lost umbrella says it was taking the scenic route.</p></div>
<div class="timer" id="timer" hidden><strong id="timer-display" aria-label="30 seconds remaining">0:30</strong><button type="button" id="start" class="button">Start 30 seconds</button><button type="button" id="reset" class="button secondary">Reset</button></div><p role="status" id="timer-status"></p>
</section><p class="host-note"><strong>Room rule:</strong> Have a go at the wording, not at someone who’s having a rough time. No date or venue has been booked.</p></section>"""

def archive(rows):
    groups = defaultdict(list)
    for row in rows:
        groups[row["edition"]].append(row)
    entries = "".join(
        f'<details class="edition"><summary><time datetime="{d}">{day(d)}</time><span>{len(items)} reviewed</span></summary><div class="grid">{ "".join(clipping(r) for r in items) }</div></details>'
        for d, items in groups.items()
    )
    return mast("Past editions", "The archive", "Selected clippings from earlier editions. Unreviewed entries aren’t carried forward.") + f'<section class="wrap section">{entries or "<p>No past clippings yet.</p>"}</section>'

def sources(rows):
    names = ", ".join(esc(x) for x in sorted({row["source"] for row in rows}))
    return mast("Behind the bill", "How a headline gets in", "Odd wording is one thing. Someone’s worst day is another.") + f"""
<section class="wrap section prose">
<h2>A human puts it on the bill</h2><p>The live site only reads the reviewed list. RSS and source preference can never put a clipping on the public bill on their own.</p>
<h2>What stays out</h2><p>Real injury, grief, abuse, disasters and scarebait. If the headline is ambiguous, read the context before deciding; if it still isn’t clear, leave it out. Don’t rank or illustrate rejected material.</p>
<h2>Credit the original</h2><p>Real clippings show their outlet and publication date and link to the source. Original mic cues and the host game are marked separately. No article bodies are republished.</p>
<h2>Sources on this bill</h2><p>{names or "No sources yet."} Individual source links are on <a href="headlines.html">the clippings</a>.</p>
</section>"""

def sitemap():
    links = "".join(f'<li><a href="{p}">{label}</a></li>' for p, label in NAV)
    return mast("Navigation", "Site map", "Find the bill, game, archive and how the desk works.") + f'<section class="wrap section prose"><ul>{links}</ul></section>'

def build(check=False):
    rows = validate(json.loads(APPROVED.read_text(encoding="utf-8")))
    pages = {
        "index.html": ("Well, that’s a headline", "Reviewed odd headlines and a friendly Straddie open mic game.", home(rows)),
        "headlines.html": ("The clippings", "Search reviewed odd headlines, source links and mic cues.", listings(rows)),
        "open-mic.html": ("Host a round", "A free three-minute audience game with made-up prompts.", host()),
        "archive.html": ("The archive", "Selected earlier editions of Straddie Headline Open Mic.", archive(rows)),
        "sources.html": ("Editorial desk", "How clippings are reviewed and credited.", sources(rows)),
        "site-map.html": ("Site map", "Navigation for Straddie Headline Open Mic.", sitemap()),
    }
    files = {ROOT / path: shell(path, *page) for path, page in pages.items()}
    files[ROOT / "assets/data/headlines.json"] = json.dumps(
        {"site": "Straddie Headline Open Mic", "mode": "editor-reviewed",
         "edition": rows[0]["edition"] if rows else None, "headlines": rows},
        ensure_ascii=False, indent=2) + "\n"
    for path, content in files.items():
        if check:
            if not path.exists() or path.read_text(encoding="utf-8") != content:
                raise SystemExit(f"Regenerate {path.relative_to(ROOT)} with python tools/refresh_site.py")
        else:
            path.write_text(content, encoding="utf-8")
    print(f"{len(files)} files {'verified' if check else 'built'}; {len(rows)} reviewed clippings.")

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    build(parser.parse_args().check)
