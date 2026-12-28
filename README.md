# MRG Home

Landing page for the Midjourney Reference Guide libraries: SREFs, Artists, Genres & Styles,
Photographic, Crashtest and Prompts. Static site, no build step.

Each library card loads its live counts and newest covers from that library's `data.json`
(the Vercel sites send `Access-Control-Allow-Origin: *`); the numbers baked into `LIBS` are
fallbacks shown until those load.

The shared top nav (between the `MRG-NAV` markers) is identical on every site. To change it,
edit `tools/apply_nav.py` and re-run it across all six repos rather than editing by hand.

## Prompts library

`prompts/` is the Prompts library. It lives here rather than in its own repo, so the site password
covers it too.
- `prompts/index.html` the page
- `prompts/data.json` `series` (id, label, count, themes) and `items`: `[n, series id, theme index, title, prompt]`
- `tools/build_prompts.py` rebuilds `data.json` from a Markdown export of the "Crashtest prompt library" doc
