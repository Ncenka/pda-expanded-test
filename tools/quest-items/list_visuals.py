"""World model of every requestable section that lacks a picture -> reports/pda-items/missing_visuals.json.
Reads vanilla configs (reference mirror), the profile's winning config files and its DLTX files named by the index.
Run after list_fetch.py. Usage: python list_visuals.py <profile>"""
import os,re,sys,json,glob
HERE=os.path.dirname(os.path.abspath(__file__)); ROOT=os.path.abspath(HERE+'/../../../..')
MO2=json.load(open(ROOT+'/workspace.paths.json'))['mo2']; VAN=ROOT+'/reference/anomaly-1.5.3/configs/'
files={os.path.relpath(p,VAN).replace('/','\\').lower():p for p in glob.glob(VAN+'**/*.ltx',recursive=True)}
dltx=[]
for line in open(ROOT+'/reports/gamma-index/%s.tsv'%sys.argv[1],encoding='utf-8-sig',errors='replace'):
    c=line.rstrip('\n').split('\t')
    if len(c)<6 or c[0]!='file' or c[2]!='win': continue
    k=c[1].lower(); p=(MO2+'/overwrite' if c[4]=='MO2 overwrite' else MO2+'/mods/'+c[4])+'/gamedata/'+c[5]
    if k.startswith('configs\\') and k.endswith('.ltx'):
        if os.path.basename(k).startswith('mod_'): dltx.append(p)
        else: files[k[8:]]=p
base={}; parent={}; over={}
def read(p,store,patch):
    cur=None
    for l in open(p,encoding='cp1251',errors='replace'):
        l=l.split(';')[0].strip()
        m=re.match(r'^([!@]{0,2})\[([^\]]+)\]\s*(?::\s*(.*))?',l)
        if m:
            cur=m.group(2).strip()
            if m.group(3) and (not patch or m.group(1) in ('','@')): parent[cur]=[x.strip() for x in m.group(3).split(',')]
            continue
        m=re.match(r'^visual\s*=\s*(\S+)',l)
        if m and cur: store[cur]=m.group(1)
for k,p in files.items():
    if not k.startswith(('plugins\\','items\\settings\\')) and 'anim' not in k: read(p,base,False)
for p in sorted(dltx,key=os.path.basename): read(p,over,True)
def visual(s,seen=()):
    if s in seen: return
    v=over.get(s) or base.get(s)
    if v: return v
    for q in reversed(parent.get(s,[])):
        v=visual(q,seen+(s,))
        if v: return v
d=json.load(open(ROOT+'/reports/pda-items/fetch_sections.json'))
done=set(d['done'])
out={s:visual(s) for s in d['all'] if s not in done}
json.dump(out,open(ROOT+'/reports/pda-items/missing_visuals.json','w'),indent=1)
by={}
for s,v in out.items(): by.setdefault((v or 'NONE').lower().removesuffix('.ogf'),[]).append(s)
print(len(out),'sections,',len(by),'models')
for v,s in sorted(by.items()): print(v,'|',' '.join(s[:6]),'+%d'%(len(s)-6) if len(s)>6 else '')
