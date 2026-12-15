"""Lists the task picture ids (icon = ...) of the reference mirrors (vanilla 1.5.3, gamma-main) that the mod does not
cover yet: tools/task_ids.json {id: [sheet, x, y, w, h]}, ids defined by vanilla textures_descr (last file by name wins)."""
import glob,json,re,os,collections
from lib import ROOT,D
LIST=ROOT+'/mods/hd-pda-icons-overhaul/tools/task_ids.json'
files=glob.glob(ROOT+'/reference/anomaly-1.5.3/configs/misc/**/*tm_*.ltx',recursive=True)+glob.glob(ROOT+'/reference/repos/gamma-main/**/*tm_*.ltx',recursive=True)
use=collections.Counter()
for f in files:
    for m in re.finditer(r'^\s*icon\s*=\s*([\w]+)',open(f,encoding='cp1251',errors='replace').read(),re.M): use[m[1]]+=1
defs={}
for f in sorted(glob.glob(D+'*.xml'),key=str.lower):
    t=re.sub(r'<!--.*?-->','',open(f,encoding='cp1251',errors='replace').read(),flags=re.S)
    for b in re.finditer(r'<file name="([^"]*)">(.*?)</file>',t,re.S):
        for m in re.finditer(r'<texture ([^>]*?)/?>',b[2]):
            a=dict(re.findall(r'(\w+)\s*=\s*"([^"]*)"',m[1]))
            if all(a.get(k) for k in('x','y','width','height')): defs[a['id']]=[b[1].split('\\')[-1],*[int(float(a[k])) for k in('x','y','width','height')]]
done=set(re.findall(r'id="([^"]*)"',open(ROOT+'/mods/hd-pda-icons-overhaul/src/01 HD pictures/gamedata/configs/ui/textures_descr/zzzz_hdpni_icons.xml').read()))
old=set(json.load(open(LIST))) if os.path.exists(LIST) else set()   # listed earlier: stays on the list
todo={i:defs[i] for i in sorted(use) if i in defs and (i not in done or i in old)}
json.dump(todo,open(LIST,'w'),indent=1)
print('used',len(use),'covered',len(set(use)&done),'todo',len(todo),'no vanilla definition:',[i for i in use if i not in defs and i not in done])
print(collections.Counter(v[0] for v in todo.values()),collections.Counter((v[3],v[4]) for v in todo.values()))
print('pictures',len({(v[0],v[1],v[2]) for v in todo.values()}))
