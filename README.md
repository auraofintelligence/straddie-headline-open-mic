# Straddie Headline Open Mic

A small, static Minjerribah clipping club and an optional three-minute room game. No event is booked. The game offers original fictional prompts and an optional browser timer; it does not collect audience names, votes, recordings or contact details.

## Edit and check

1. Read the whole context before adding a real clipping. Leave it out if the joke depends on harm or if the context is unclear.
2. Edit `data/editorial.json` with the headline, HTTPS source link, publication date, edition date, category and an original mic cue. Preserve the headline’s wording and credit the outlet. The category options are in the generator.
3. Run `python tools/refresh_site.py`, review the diff and check the home, clippings, archive and host card before publishing.

```sh
python tools/refresh_site.py
python -m unittest discover -s tests -v
python tools/refresh_site.py --check
python -m http.server 4173
```

All six existing HTML routes are generated and still available. The JSON and HTML are built solely from the manually maintained list. An extra guard catches common harm wording, but it is not a substitute for context review. Old feed files and article-specific artwork were removed from the site tree; their original snapshots remain in Git history. The old feed list is retained only as a historical source inventory and is not fetched by the build. The GitHub workflow validates checked-in output; it does not fetch, rank or publish stories.

If introducing news scouting later, keep candidates out of any public commit or deployed artifact until an editor approves them. Source preference can help a human decide where to look, not what to publish.
