"""Insert the shared Midjourney Reference Guide nav bar into each library's index.html.

Run from the folder that holds all six repos:  python3 mrg-home/tools/apply_nav.py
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
    ('mrg-home/prompts', 'Prompts', 'https://mrg-home.vercel.app/prompts/'),  # a folder in mrg-home
]

CSS = """.mrg-nav{position:relative;z-index:10;border-bottom:1px solid var(--line);background:var(--bg)}
.mrg-nav .in{max-width:1240px;margin:0 auto;padding:0 20px;min-height:56px;display:flex;align-items:center;gap:24px}
.mrg-nav .brand{display:flex;align-items:center;gap:10px;color:var(--ink);text-decoration:none;font-weight:500;font-size:15px;letter-spacing:-.01em;white-space:nowrap}
.mrg-nav .brand i{height:22px;padding:0 6px;border-radius:6px;background:var(--ink);color:var(--bg);display:grid;place-items:center;font:600 11px/1 Inter,sans-serif;font-style:normal;letter-spacing:0}
.mrg-nav ul{list-style:none;margin:0 0 0 auto;padding:0;display:flex;gap:22px}
.mrg-nav li{flex:none}
.mrg-nav ul a{display:flex;align-items:center;min-height:56px;color:var(--mute);text-decoration:none;border-bottom:1px solid transparent;margin-bottom:-1px;white-space:nowrap}
.mrg-nav ul a:hover{color:var(--ink)}
.mrg-nav ul a[aria-current]{color:var(--ink);border-bottom-color:var(--ink)}
.mrg-nav .burger{display:none}
@media(max-width:940px){
.mrg-nav .in{gap:12px}
.mrg-nav .brand{flex:1;min-width:0;overflow:hidden;text-overflow:ellipsis}
.mrg-nav .burger{display:grid;place-items:center;flex:none;width:44px;height:44px;margin-right:-10px;border:0;border-radius:10px;background:none;color:var(--ink);cursor:pointer;-webkit-tap-highlight-color:transparent}
@media(hover:hover){.mrg-nav .burger:hover{background:var(--line)}}
.mrg-nav .burger svg{width:22px;height:22px}
.mrg-nav .burger line{transition:transform .2s,opacity .2s;transform-origin:12px 12px}
.mrg-nav.open .burger .l1{transform:translateY(5px) rotate(45deg)}
.mrg-nav.open .burger .l2{opacity:0}
.mrg-nav.open .burger .l3{transform:translateY(-5px) rotate(-45deg)}
.mrg-nav ul{display:none;position:absolute;top:100%;left:0;right:0;margin:0;padding:6px 20px 14px;flex-direction:column;gap:0;background:var(--bg);border-bottom:1px solid var(--line);box-shadow:0 18px 30px -18px rgba(0,0,0,.3)}
.mrg-nav.open ul{display:flex}
.mrg-nav ul li+li{border-top:1px solid var(--line)}
.mrg-nav ul a{min-height:52px;margin:0;border:0;font-size:14px}
.mrg-nav ul a[aria-current]{border:0;font-weight:500}
.mrg-nav ul a[aria-current]::after{content:"";width:6px;height:6px;border-radius:50%;background:var(--ink);margin-left:10px}
}"""


JS = """<script>{const n=document.querySelector('.mrg-nav'),b=n&&n.querySelector('.burger');if(b){const set=o=>{n.classList.toggle('open',o);b.setAttribute('aria-expanded',o);b.setAttribute('aria-label',o?'Close menu':'Open menu')};b.addEventListener('click',e=>{e.stopPropagation();set(!n.classList.contains('open'))});document.addEventListener('click',e=>{if(!n.contains(e.target))set(false)});document.addEventListener('keydown',e=>{if(e.key==='Escape'&&n.classList.contains('open')){set(false);b.focus()}});matchMedia('(min-width:941px)').addEventListener('change',()=>set(false))}}</script>"""


def nav_html(current):
    items = ''.join(
        f'<li><a href="{href}"{" aria-current=\"page\"" if repo == current else ""}>{label}</a></li>'
        for repo, label, href in SITES)
    return (f'<nav class="mrg-nav cap" aria-label="Midjourney Reference Guide"><div class="in">'
            f'<a class="brand" href="{HOME}"{" aria-current=\"page\"" if current == "home" else ""}>'
            f'<i aria-hidden="true">MRG</i>Midjourney Reference Guide</a>'
            f'<button class="burger" type="button" aria-expanded="false" aria-controls="mrg-menu" aria-label="Open menu">'
            f'<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" aria-hidden="true">'
            f'<line class="l1" x1="4" y1="7" x2="20" y2="7"/><line class="l2" x1="4" y1="12" x2="20" y2="12"/><line class="l3" x1="4" y1="17" x2="20" y2="17"/></svg></button>'
            f'<ul id="mrg-menu">{items}</ul></div></nav>')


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
