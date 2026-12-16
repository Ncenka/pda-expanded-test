"""Copies into reports/pda-items/gd/ the models and textures of tools/visuals.json, taking the winning
loose copy of the profile (else unpacked vanilla). Winners by tools/who-ships.ps1.
Usage: python stage_batch.py <profile> [models.json, default visuals.json]"""
import os,re,sys,json,shutil,subprocess
HERE=os.path.dirname(os.path.abspath(__file__)); ROOT=os.path.abspath(HERE+'/../../../..')
MO2=json.load(open(ROOT+'/workspace.paths.json'))['mo2']; VAN=ROOT+'/external/unpacked/anomaly/'; DST=ROOT+'/reports/pda-items/gd/'
def winners(rels):
    """rel -> winning loose copy among the mods of the profile (tools/who-ships.ps1)."""
    q=','.join("'%s'"%r.replace('/','\\').replace("'","''") for r in rels)
    cmd="& '%s/tools/who-ships.ps1' -Profile '%s' -PassThru -Path %s | ForEach-Object { [pscustomobject]@{p=$_.Path;f=($_.Mods|Where-Object State -eq '+'|Select-Object -First 1).File} } | ConvertTo-Json -Compress"%(ROOT,sys.argv[1],q)
    out=subprocess.run(['powershell','-NoProfile','-ExecutionPolicy','Bypass','-Command',cmd],capture_output=True,text=True,check=True).stdout
    r=json.loads(out); r=r if isinstance(r,list) else [r]
    return {x['p'].replace('\\','/').lower():x['f'] for x in r if x['f']}
win={}
def lookup(rels):
    rels=[r for r in rels if r.lower() not in win]
    for i in range(0,len(rels),80):
        w=winners(rels[i:i+80])
        for r in rels[i:i+80]: win[r.lower()]=w.get(r.lower())
def source(rel):
    p=win.get(rel.lower())
    if p: return p
    for d in (VAN,ROOT+'/external/unpacked/monsters_tmp/'):   # the second has the vanilla organ models (it_*)
        if os.path.exists(d+rel): return d+rel
def stage(rel):
    src=source(rel)
    if not src: return False
    os.makedirs(os.path.dirname(DST+rel),exist_ok=True); shutil.copyfile(src,DST+rel); return True
vis={k:v.replace('\\','/').removesuffix('.ogf') for k,v in json.load(open(HERE+'/'+(sys.argv[2] if len(sys.argv)>2 else 'visuals.json'))).items()}
lookup(sorted({'meshes/%s.ogf'%v for v in vis.values()}))
names={}
for sec,v in sorted(vis.items()):
    if not stage('meshes/%s.ogf'%v): print('NO MESH',sec,v); continue
    names[sec]={s.decode().replace('\\','/') for s in re.findall(rb'([A-Za-z0-9_\-#$ .]+(?:\\[A-Za-z0-9_\-#$ .]+)+)\x00',open(DST+'meshes/%s.ogf'%v,'rb').read())}
lookup(sorted({'textures/%s%s.dds'%(n,x) for ns in names.values() for n in (m.removesuffix('.dds') for m in ns) for x in ('','_bump','_bump#')}))
for sec,ns in names.items():
    found=[n for n in ns if stage('textures/%s.dds'%n.removesuffix('.dds'))]
    for n in found: stage('textures/%s_bump.dds'%n); stage('textures/%s_bump#.dds'%n)
    if not found: print('NO TEXTURE',sec,ns)
print('staged',len(names))
