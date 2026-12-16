"""Copies the mutant models and textures the GAMMA profile loads into reports/pda-items/gd/.
python mutant_stage.py   (models: MODELS; textures are read from the model files)."""
import os,re,json,shutil
HERE=os.path.dirname(os.path.abspath(__file__)); ROOT=HERE+'/../../../..'
P=json.load(open(ROOT+'/workspace.paths.json'))
MO2=next(v for k,v in P.items() if 'gamma' in k.lower() or 'mo2' in k.lower())
ini=open(MO2+'/ModOrganizer.ini',encoding='utf-8').read()
profile=re.search(r'selected_profile=@ByteArray\((.*?)\)',ini).group(1)
ENABLED=[l[1:].strip() for l in open(f'{MO2}/profiles/{profile}/modlist.txt',encoding='utf-8') if l.startswith('+')]   # top = wins
def find(rel):
    for m in ENABLED:
        p=f'{MO2}/mods/{m}/gamedata/{rel}'
        if os.path.exists(p): return p
    p=ROOT+'/external/unpacked/anomaly/'+rel
    return p if os.path.exists(p) else None
def stage(rel,need=True):
    src=find(rel)
    if not src:
        if need: print('missing',rel)
        return None
    dst=ROOT+'/reports/pda-items/gd/'+rel; os.makedirs(os.path.dirname(dst),exist_ok=True); shutil.copyfile(src,dst)
    return src
# hunted species with no picture in HD PDA Icons (mutant_portraits.py renders them)
MODELS={'boar':'mutant_boar/mutant_boar_strong','dog':'dog/dog_red','pseudodog':'pseudodog/pseudodog_big','flesh':'flesh/flesh','gigant':'psevdogigant/psevdogigant_big',
'psysucker':'psysucker/psysucker_white','poltergeist':'poltergeist/poltergeist','lurker':'lurker/lurker','cat':'cat/cat_normal','fracture':'fracture/fracture',
'tushkano':'tushkano/tushkano','karlik':'karlik/karlik','chimera':'chimera/chimera'}
for n,m in MODELS.items():
    src=stage('meshes/monsters/'+m+'.ogf')
    if not src: continue
    print(n,src)
    for t in sorted(set(re.findall(rb"(?i)[a-z0-9_]+\\[a-z0-9_\\]+",open(src,'rb').read()))):
        t=t.decode().replace('\\','/'); rel='textures/'+t
        if stage(rel+'.dds',False): stage(rel+'_bump.dds',False); stage(rel+'_bump#.dds',False); print('  tex',rel)
        elif stage('meshes/'+t+'.omf',False): print('  omf',t)
# the tushkano's surroundings: things of known size, so it looks as small as it is
for t in ['grnd/grnd_dirt_dark','ston/ston_stena_pod_09']: stage('textures/'+t+'.dds'); stage('textures/'+t+'_bump.dds',False); stage('textures/'+t+'_bump#.dds',False)
for f in ['dynamics/balon/bochka_close_1','dynamics/box/box_wood_01']:
    src=stage('meshes/'+f+'.ogf')
    for t in sorted(set(re.findall(rb"(?i)[a-z0-9_]+\\[a-z0-9_\\]+",open(src,'rb').read()))):
        rel='textures/'+t.decode().replace('\\','/')
        if stage(rel+'.dds',False): stage(rel+'_bump.dds',False); stage(rel+'_bump#.dds',False); print('prop tex',rel)
