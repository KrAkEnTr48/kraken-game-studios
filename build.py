"""Rebuild the portable ZIP, role catalog and browser demo. Run from the project root."""
import csv
import hashlib
import json
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent
DOCS = ROOT/'docs'
SKILL = ROOT/'skills'/'kraken-game-studios'
ARCHIVE = DOCS/'kraken-game-studios.zip'

def main():
    if (ROOT/'LICENSE').read_bytes() != (SKILL/'LICENSE').read_bytes():
        raise RuntimeError('Inconsistent licenses')
    (DOCS/'license.txt').write_bytes((ROOT/'LICENSE').read_bytes())
    assets = SKILL/'assets'
    (DOCS/'media'/'k.svg').write_bytes((assets/'icon.svg').read_bytes())
    demo = (assets/'arena.html').read_text(encoding='utf-8')
    demo = demo.replace("let l='en',t=C.en,", "let l=new URLSearchParams(location.search).get('lang')==='tr'?'tr':'en',t=C[l],")
    (DOCS/'demo.html').write_bytes(demo.encode('utf-8'))
    template = (assets/'studio.html').read_text(encoding='utf-8')
    translations = template.split('const local=Object.fromEntries(' + chr(96),1)[1].split(chr(96),1)[0]
    lookup = {line.split('|')[0]:line.split('|')[1:] for line in translations.splitlines()}
    with (assets/'roles.csv').open(encoding='utf-8',newline='') as f:
        roles = list(csv.DictReader(f))
    if len(roles)!=60 or len(lookup)!=60:
        raise ValueError('Expected 60 role records')
    for role in roles:
        role['taskTR'],role['checkTR'] = lookup[role['id']]
    data = 'window.studioRoles='+json.dumps(roles,ensure_ascii=False,separators=(',',':'))+';\n'
    (DOCS/'roster.js').write_bytes(data.encode('utf-8'))
    with zipfile.ZipFile(ARCHIVE, 'w') as z:
        for path in sorted(SKILL.rglob('*')):
            if path.is_symlink():
                raise ValueError('Symlinks are unsupported')
            if not path.is_file() or '__pycache__' in path.parts or path.suffix=='.pyc':
                continue
            if path.name.startswith('.') or any(x.startswith('.') for x in path.relative_to(SKILL).parts):
                raise ValueError('Unexpected hidden file')
            entry = zipfile.ZipInfo(path.relative_to(SKILL.parent).as_posix(),(2027,1,1,0,0,0))
            entry.create_system = 3
            entry.external_attr = 0o100644 << 16
            z.writestr(entry,path.read_bytes(),compress_type=zipfile.ZIP_DEFLATED,compresslevel=9)
    digest = hashlib.sha256(ARCHIVE.read_bytes()).hexdigest()
    (DOCS/'SHA256SUMS.txt').write_bytes((digest+'  '+ARCHIVE.name+'\n').encode('ascii'))
    print(ARCHIVE.name,digest)

if __name__=='__main__':
    main()
