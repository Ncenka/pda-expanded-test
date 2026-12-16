"""Paints the renders (reports/pda-items/out, made by render/other/held/parts/batch.py; mutants: mut/final) and writes the mod's texture sheet,
its description xml and the list of covered item sections.
Needs reports/pda-hd (HD PDA Icons prep.py): the original pictures give the colours."""
import os,sys,json,cv2,numpy as np
HERE=os.path.dirname(os.path.abspath(__file__)); ROOT=HERE+'/../../../..'
HDPDA=HERE+'/..'; sys.path.insert(0,HDPDA); from style import paint
WORK=ROOT+'/reports/pda-items'; GD=HERE+'/../../src/02 Quest item pictures/gamedata/'
def glow(p,item):
    """Artefacts: a darker background and a soft halo in the artefact's own colour, to spot them at a glance."""
    h,w=item.shape; m=cv2.GaussianBlur(item,(0,0),1)[...,None]; f=p.astype(np.float32)/255
    col=np.percentile(f[item>.5],85,axis=0); col=col/max(col.max(),1e-3); col=.75*col+.25       # bright, keeps the hue
    near=cv2.GaussianBlur(item,(0,0),w/60); far=cv2.GaussianBlur(item,(0,0),w/18)
    halo=(np.clip(near*1.1+far*.9,0,1)[...,None]*(1-m))*.75
    f=f*(m+(1-m)*DARK); f=1-(1-f)*(1-halo*col)
    return (np.clip(f,0,1)*255).round().astype(np.uint8)
DARK=.72   # brightness left of an artefact picture's background
# render (out/<name>.png), original picture that gives the colours, its share in the background, item sections
ITEMS=json.load(open(HERE+'/items.json',encoding='utf-8'))
man=json.load(open(ROOT+'/reports/pda-hd/man.json'))
def original(k): return cv2.imread(ROOT+f"/reports/pda-hd/in/{man[k]['n']}.png")[16:-16,16:-16]
src=open(HDPDA+'/pack.py',encoding='utf-8').read(); ns={'np':np}
exec(src[src.index('def bc1'):src.index("if __name__")],ns)          # the DXT1 encoder of HD PDA Icons

W,H,CW,CH,G,SHEET,SHEET_H=252,143,256,152,2,4096,4096
atlas=np.zeros((SHEET_H,SHEET,3),np.uint8); tex=[]; sections=[]
assert len(ITEMS)<=SHEET//CW*(SHEET_H//CH),'sheet full'
for i,(name,orig,tint,secs) in enumerate(ITEMS):
    if name.startswith('m_'): p=cv2.imread(f'{WORK}/mut/final/{name[2:]}.png')   # mutants come painted from mutant_compose.py
    else:
        a=cv2.imread(f'{WORK}/out/{name}.png'); m=cv2.imread(f'{WORK}/out/{name}_mask.png',-1)[...,3]/255.
        p=paint(a,original('ui_inGame2_'+orig),m,0,1.15,2,.22) if name.startswith('i_') else paint(a,original('ui_inGame2_'+orig),m,tint,1.2,2,.35) if name.startswith('p_') else paint(a,original('ui_inGame2_'+orig),m,tint,1.3,2,.3) if name.startswith('af_') else paint(a,original('ui_inGame2_'+orig),m,tint)
    if name.startswith('af_'): p=glow(p,cv2.imread(f'{WORK}/out/{name}_item.png',-1)[...,3].astype(np.float32)/255)
    x,y=i%(SHEET//CW)*CW,i//(SHEET//CW)*CH
    atlas[y:y+CH,x:x+CW]=cv2.copyMakeBorder(cv2.resize(p,(W,H),interpolation=cv2.INTER_AREA),G,CH-H-G,G,CW-W-G,cv2.BORDER_REPLICATE)
    for s in secs: tex.append('\t\t<texture id="qip_%s" x="%d" y="%d" width="%d" height="%d" />'%(s,x+G,y+G,W,H)); sections.append(s)
assert len(sections)==len(set(sections)),'a section is listed twice'
def write(rel,data,mode='w'):
    os.makedirs(os.path.dirname(GD+rel),exist_ok=True)
    with open(GD+rel,mode,**({} if 'b' in mode else {'newline':'\r\n'})) as f: f.write(data)
write('textures/ui/ui_qip_icons.dds',ns['bc1'](atlas[...,::-1]),'wb')
write('configs/ui/textures_descr/zzzz_qip_icons.xml','\n'.join(['<w>','\t<file name="ui\\ui_qip_icons">']+tex+['\t</file>','</w>','']))
write('configs/items/settings/qip_pictures.ltx','; item sections that have a picture (texture id qip_<section>); made by tools/build_sheet.py\n[pictures]\n'+''.join(s+'\n' for s in sections))
cv2.imwrite(WORK+'/atlas_qip.png',atlas)
print(len(ITEMS),'pictures,',len(sections),'sections')
