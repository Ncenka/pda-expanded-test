"""Builds reports/pda-items/gd/ from gd_files.tsv: "relative path<TAB>mod" (no mod = unpacked vanilla, external/unpacked/anomaly)."""
import os,shutil,sys,json
HERE=os.path.dirname(os.path.abspath(__file__)); ROOT=HERE+'/../../../..'
MODS=json.load(open(ROOT+'/workspace.paths.json'))
MODS=next(v for k,v in MODS.items() if 'gamma' in k.lower() or 'mo2' in k.lower())+'/mods/'
for line in open(HERE+'/gd_files.tsv',encoding='utf-8'):
    rel,mod=line.rstrip('\n').split('\t')
    src=(MODS+mod+'/gamedata/' if mod else ROOT+'/external/unpacked/anomaly/')+rel; dst=ROOT+'/reports/pda-items/gd/'+rel
    if not os.path.exists(src): print('missing',src); continue
    os.makedirs(os.path.dirname(dst),exist_ok=True); shutil.copyfile(src,dst)
