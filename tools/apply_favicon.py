"""Copy the MRG favicon set into each site and link it from <head>. Idempotent."""
import re, shutil, pathlib
REPOS=['mrg-home','mrg-srefs','mrg-artists','mrg-styles','mrg-photo','mrg-crashtest']
FILES=['favicon.ico','favicon-32.png','apple-touch-icon.png','icon-512.png']
TAGS=('<!-- MRG-ICON --><link rel="icon" href="favicon.ico" sizes="any">'
      '<link rel="icon" type="image/png" sizes="32x32" href="favicon-32.png">'
      '<link rel="apple-touch-icon" href="apple-touch-icon.png">'
      '<meta name="theme-color" content="#efeff1"><!-- /MRG-ICON -->\n')
for r in REPOS:
    for f in FILES: shutil.copy(f'icon/out/{f}', f'{r}/{f}')
    p=pathlib.Path(r)/'index.html'; s=p.read_text()
    s=re.sub(r'<!-- MRG-ICON -->.*?<!-- /MRG-ICON -->\n','',s)
    s=re.sub(r'(<meta name="viewport"[^>]*>\n)', lambda m: m.group(1)+TAGS, s, count=1)
    assert s.count('MRG-ICON')==2, r
    p.write_text(s); print('icon added:', r)
