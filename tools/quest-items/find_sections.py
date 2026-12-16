"""Prints where item sections are defined, and the world model list_visuals.py resolved for them.
Usage: python find_sections.py <profile> <section> [section ...]"""
import os,re,sys
exec(open(os.path.dirname(os.path.abspath(__file__))+'/list_visuals.py',encoding='utf-8').read().split("d=json.load")[0].replace('__file__',repr(os.path.abspath(__file__))))
for s in sys.argv[2:]:
    print(s,base.get(s),over.get(s),parent.get(s))
    for p in list(files.values())+dltx:
        for i,l in enumerate(open(p,encoding='cp1251',errors='replace')):
            if re.match(r'^[!@]{0,2}\[%s\]'%re.escape(s),l): print('   ',p[-90:],i+1,l.strip())
