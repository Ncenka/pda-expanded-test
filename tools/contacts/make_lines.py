"""Writes the phrases of the Contacts dialogue into the game's XML: python tools/contacts/make_lines.py
Edit tools/contacts/phrases.txt, never ui_st_pdax_contacts_lines.xml. The counts per kind are VARIANTS in pdax_contacts.script."""
import os, re
from xml.sax.saxutils import escape
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, '..', '..', 'src', '11 Better Contacts', 'gamedata', 'configs', 'text')
COUNT = {'npc_story': 3, 'npc_items': 3, 'npc_here': 3, 'npc_wait': 3, 'me_ok': 3, 'me_where': 2}

sections, name = {}, None
for n, line in enumerate(open(os.path.join(HERE, 'phrases.txt'), encoding='utf-8-sig'), 1):
    line = line.strip()
    if not line or line.startswith('#'):
        continue
    if m := re.fullmatch(r'\[(.+)\]', line):
        name = m[1]
        assert name not in sections, f'line {n}: [{name}] twice'
        sections[name] = {'EN': [], 'RU': []}
    elif (m := re.fullmatch(r'(EN|RU):\s*(.+)', line)) and name:
        sections[name][m[1]].append(m[2])
    else:
        raise SystemExit(f'phrases.txt line {n}: expected "EN: text" or "RU: text": {line}')

rows = []
for name, s in sections.items():
    kind, _, faction = name.partition(' ')
    want = COUNT[kind] if faction else 1
    if not len(s['EN']) == len(s['RU']) == want:
        raise SystemExit(f'[{name}]: {want} EN and {want} RU phrases expected, found {len(s["EN"])} and {len(s["RU"])}')
    if name == 'which_task' and not all(s[l][0].count('%s') == 1 for l in s):
        raise SystemExit('[which_task]: exactly one %s expected in each language')
    for i, pair in enumerate(zip(s['EN'], s['RU']), 1):
        rows.append((f'st_pdax_ct_{kind}_{faction}_{i}' if faction else f'st_pdax_ct_{name}', pair))
TYPO = str.maketrans({'\u2019': "'", '\u2018': "'", '\u201c': '"', '\u201d': '"', '\u2013': '-', '\u2014': '-', '\u2026': '...'})
for n, lang in enumerate(('eng', 'rus')):
    x = ['<?xml version="1.0" encoding="windows-1251"?>', '<!-- Written by tools/contacts/make_lines.py: edit tools/contacts/phrases.txt -->', '<string_table>']
    for id_, l in rows:
        x += [f'\t<string id="{id_}">', f'\t\t<text>{escape(l[n].translate(TYPO) if n == 0 else l[n])}</text>', '\t</string>']
    x += ['</string_table>', '']
    data = '\r\n'.join(x).encode('ascii' if lang == 'eng' else 'cp1251')
    open(os.path.join(OUT, lang, 'ui_st_pdax_contacts_lines.xml'), 'wb').write(data)
print(len(rows), 'phrases per language')
