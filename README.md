# MRG Home

Landing page for the Midjourney Reference Guide libraries: SREFs, Artists, Genres & Styles,
Photographic and Crashtest. Static site, no build step: `index.html` only.

Each library card loads its live counts and newest covers from that library's `data.json`
(the Vercel sites send `Access-Control-Allow-Origin: *`); the numbers baked into `LIBS` are
fallbacks shown until those load.

The shared top nav (between the `MRG-NAV` markers) is identical on every site. To change it,
edit `shared/apply_nav.py` and re-run it across all six repos rather than editing by hand.
