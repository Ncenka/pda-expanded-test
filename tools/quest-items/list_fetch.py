"""Lists every item section a "bring item" quest can ask for and which still lack a picture.
Reads the winning task configs and fetch_list.ltx named by the index (run tools/gamma-index.ps1 first).
Usage: python list_fetch.py <profile>  ->  reports/pda-items/fetch_sections.json"""
import os,re,sys,json,glob,collections
HERE=os.path.dirname(os.path.abspath(__file__)); ROOT=os.path.abspath(HERE+'/../../../..')
MO2=json.load(open(ROOT+'/workspace.paths.json'))['mo2']
files={os.path.basename(p).lower():p for p in glob.glob(ROOT+'/reference/anomaly-1.5.3/configs/misc/task/*.ltx')}
dltx=[]; fetch=None
for line in open(ROOT+'/reports/gamma-index/%s.tsv'%sys.argv[1],encoding='utf-8-sig',errors='replace'):
    c=line.rstrip('\n').split('\t')
    if len(c)<6 or c[0]!='file' or c[2]!='win': continue
    k=c[1].lower(); p=(MO2+'/overwrite' if c[4]=='MO2 overwrite' else MO2+'/mods/'+c[4])+'/gamedata/'+c[5]
    if k.startswith('configs\\misc\\task\\') and k.endswith('.ltx'):
        if os.path.basename(k).startswith('mod_'): dltx.append(p)
        else: files[k.split('\\')[-1]]=p
    elif k=='configs\\items\\settings\\fetch_list.ltx': fetch=p
def read(p): return [l.split(';')[0].strip() for l in open(p,encoding='cp1251',errors='replace')]
lists=collections.defaultdict(list); cur=None
for l in read(fetch):
    if l.startswith('['): cur=l[1:l.index(']')]
    elif l and cur: lists[cur].append(l.split('=')[0].strip())
src=collections.defaultdict(set)
for p in list(files.values())+dltx:
    text='\n'.join(read(p))
    for fn,args in re.findall(r'(setup_generic_fetch_task|setup_fetch_task|setup_supplies_fetch_task_lostzone_patch)\s*\(([^)]*)\)',text):
        a=args.split(':')
        if fn=='setup_generic_fetch_task':
            for s in a[2:]:
                if not s.strip().isdigit(): src[s].add('fixed')   # counts stand between the sections
        elif fn=='setup_fetch_task':
            t=a[1]
            if t=='patch_general':
                src['(patches)'].add(t); continue
            cats=[c for c in lists if c.startswith('weapons')] if t=='weapons' else ['supplies','drink'] if t=='supplies' else [t]
            for c in cats:
                for s in lists.get(c,[]): src[s].add(t)
        else: src['(patches)'].add('patch_general')
src.pop('(patches)',None)
for f in ['army','bandit','csky','dolg','ecolog','freedom','greh','isg','killer','monolith','renegade','stalker']:
    src[f+'_patch'].add('patch')
done={l for l in read(HERE+'/../../src/02 Quest item pictures/gamedata/configs/items/settings/qip_pictures.ltx') if l and l[0]!='['}   # what the mod ships
out={'all':{s:sorted(v) for s,v in sorted(src.items())},'done':sorted(done&set(src)),'done_unused':sorted(done-set(src))}
os.makedirs(ROOT+'/reports/pda-items',exist_ok=True)
json.dump(out,open(ROOT+'/reports/pda-items/fetch_sections.json','w'),indent=1)
miss=[s for s in out['all'] if s not in done]
print(len(files),'task files,',len(dltx),'dltx;',fetch)
print('requestable',len(src),'done',len(out['done']),'missing',len(miss),'done-but-unused',out['done_unused'])
by=collections.defaultdict(list)
for s in miss: by[','.join(out['all'][s])].append(s)
for k,v in sorted(by.items()): print('##',k,len(v),' '.join(v))
