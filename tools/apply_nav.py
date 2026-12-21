"""Insert the shared Midjourney Reference Guide nav bar into each library's index.html.

Run from /home/claude:  python3 shared/apply_nav.py
Idempotent: replaces any earlier copy between the MRG-NAV markers.
"""
import re, sys, pathlib

HOME = 'https://mrg-home.vercel.app/'
SITES = [
    ('mrg-srefs', 'SREFs', 'https://mrg-srefs.vercel.app/'),
    ('mrg-artists', 'Artists', 'https://mrg-artists.vercel.app/'),
    ('mrg-styles', 'Genres &amp; Styles', 'https://mrg-styles.vercel.app/'),
    ('mrg-photo', 'Photographic', 'https://mrg-photo.vercel.app/'),
    ('mrg-crashtest', 'Crashtest', 'https://mrg-crashtest.vercel.app/'),
]

CSS = """.mrg-nav{border-bottom:1px solid var(--line);background:var(--bg)}
.mrg-nav .in{max-width:1240px;margin:0 auto;padding:0 20px;min-height:56px;display:flex;align-items:center;gap:24px}
.mrg-nav .brand{display:flex;align-items:center;gap:10px;color:var(--ink);text-decoration:none;font-weight:500;font-size:15px;letter-spacing:-.01em;white-space:nowrap}
.mrg-nav .brand i{height:22px;padding:0 6px;border-radius:6px;background:var(--ink);color:var(--bg);display:grid;place-items:center;font:600 11px/1 Inter,sans-serif;font-style:normal;letter-spacing:0}
.mrg-nav ul{list-style:none;margin:0 0 0 auto;padding:0;display:flex;gap:22px}
.mrg-nav li{flex:none}
.mrg-nav ul a{display:flex;align-items:center;min-height:56px;color:var(--mute);text-decoration:none;border-bottom:1px solid transparent;margin-bottom:-1px;white-space:nowrap}
.mrg-nav ul a:hover{color:var(--ink)}
.mrg-nav ul a[aria-current]{color:var(--ink);border-bottom-color:var(--ink)}
@media(max-width:860px){.mrg-nav .in{flex-wrap:wrap;gap:0;padding:0}.mrg-nav .brand{padding:14px 20px 4px}.mrg-nav ul{flex-basis:100%;margin:0;padding:0 20px;gap:20px;overflow-x:auto;scrollbar-width:none}.mrg-nav ul::-webkit-scrollbar{display:none}.mrg-nav ul a{min-height:44px}}"""


JS = """<script>{const u=document.querySelector('.mrg-nav ul'),a=u&&u.querySelector('[aria-current]');if(a&&u.scrollWidth>u.clientWidth)u.scrollLeft=a.offsetLeft-(u.clientWidth-a.offsetWidth)/2}</script>"""


def nav_html(current):
    items = ''.join(
        f'<li><a href="{href}"{" aria-current=\"page\"" if repo == current else ""}>{label}</a></li>'
        for repo, label, href in SITES)
    return (f'<nav class="mrg-nav cap" aria-label="Midjourney Reference Guide"><div class="in">'
            f'<a class="brand" href="{HOME}"{" aria-current=\"page\"" if current == "home" else ""}>'
            f'<i aria-hidden="true">MRG</i>Midjourney Reference Guide</a><ul>{items}</ul></div></nav>')


def block(current):
    return f'<!-- MRG-NAV -->\n<style>\n{CSS}\n</style>\n{nav_html(current)}\n{JS}\n<!-- /MRG-NAV -->\n'


def apply(repo):
    p = pathlib.Path(repo) / 'index.html'
    s = p.read_text()
    s = re.sub(r'<!-- MRG-NAV -->.*?<!-- /MRG-NAV -->\n', '', s, flags=re.S)
    # retire the earlier, empty header nav hook
    s = re.sub(r'\.site-nav\{[^\n]*\n', '', s)
    s = re.sub(r'  <nav class="site-nav[^\n]*</nav>\n', '', s)
    s = re.sub(r"const SITES=\[\];[^\n]*\n", '', s)
    s = re.sub(r"if\(SITES\.length\)\{[^\n]*\n", '', s)
    assert '<body>\n' in s
    s = s.replace('<body>\n', '<body>\n' + block('home' if repo == 'mrg-home' else repo), 1)
    p.write_text(s)
    assert 'SITES' not in s and 'site-nav' not in s, repo


if __name__ == '__main__':
    for repo, *_ in SITES + [('mrg-home',)]:
        apply(repo)
        print('nav applied:', repo)
