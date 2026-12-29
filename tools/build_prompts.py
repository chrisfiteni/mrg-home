"""Turn the prompt library document (exported as Markdown) into prompts/data.json.

usage: python3 tools/build_prompts.py <export.md>      (run from the mrg-home folder)

Expects:  ## Series  /  ### Theme  /  1. **Title**: prompt text
A new series heading needs an id in IDS below.
"""
import html, json, pathlib, re, sys

IDS = {
    'Moon Patrol mix': 'moon', 'Bombshells': 'women', 'Bombshells & Horsepower': 'cars',
    'She-devils': 'devils', 'Surf women': 'surf', 'Rollergirls': 'roller',
    'Paul Rentler-inspired': 'rentler', 'Jim Madison-inspired': 'madison',
    'Garbage Pail Kids-style': 'gpk', 'Capes & Masks': 'capes', 'Creature Feature': 'creature',
}
KEEP_TITLE = {'gpk'}  # these prompts only make sense with the name in front

clean = lambda s: re.sub(r'\\([^\w\s])', r'\1', html.unescape(s)).strip()
series, items, cur = [], [], None
for line in pathlib.Path(sys.argv[1]).read_text().splitlines():
    if line.startswith('## '):
        name = clean(line[3:])
        cur = {'id': IDS[name], 'label': name, 'count': 0, 'themes': []}
        if cur['id'] in KEEP_TITLE:
            cur['keepTitle'] = True
        series.append(cur)
    elif line.startswith('### '):
        cur['themes'].append(clean(line[4:]))
    elif cur and (m := re.match(r'Optional style line: (.+)', line)):
        cur['style'] = clean(m[1])
    elif cur and (m := re.match(r'\s*(\d+)\. (.+)$', line)):
        t = re.match(r'\*\*(.+?)\*\*:? ?:?\s*(.+)$', m[2])
        assert t, line
        cur['count'] += 1
        assert int(m[1]) == cur['count'], f"{cur['label']}: numbering breaks at {line}"
        items.append([cur['count'], cur['id'], len(cur['themes']) - 1, clean(t[1]), clean(t[2])])
out = pathlib.Path(__file__).resolve().parent.parent / 'prompts' / 'data.json'
out.write_text(json.dumps({'series': series, 'items': items}, ensure_ascii=False, separators=(',', ':')))
for s in series:
    print(f"{s['count']:4} {s['label']} ({len(s['themes'])} themes)")
print(len(items), 'prompts')
