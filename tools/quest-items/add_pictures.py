"""Paints finished item renders (reports/pda-items/out/i_<name>.png + _mask) like build_sheet.py and puts each into the finished 02 sheet
(put_picture.py: a free cell, new ids in the description). Then run tools/scanlines.py and add the ids to qip_pictures.ltx.
Usage: python add_pictures.py <name>=<original picture> <section>[,<section>...] ...   e.g. guitar_a=Instrumenti guitar_a"""
import os,sys,json,subprocess,cv2
HERE=os.path.dirname(os.path.abspath(__file__)); ROOT=HERE+'/../../../..'; HDPDA=HERE+'/..'
sys.path.insert(0,HDPDA); from style import paint
WORK=ROOT+'/reports/pda-items'; man=json.load(open(ROOT+'/reports/pda-hd/man.json'))
def original(k): return cv2.imread(ROOT+f"/reports/pda-hd/in/{man[k]['n']}.png")[16:-16,16:-16]
a=sys.argv[1:]
for spec,secs in zip(a[::2],a[1::2]):
    name,orig=spec.split('='); secs=secs.split(',')
    img=cv2.imread(f'{WORK}/out/i_{name}.png'); m=cv2.imread(f'{WORK}/out/i_{name}_mask.png',-1)[...,3]/255.
    p=paint(img,original('ui_inGame2_'+orig),m,0,1.15,2,.22)
    os.makedirs(WORK+'/final',exist_ok=True); png=f'{WORK}/final/{name}.png'; cv2.imwrite(png,p)
    subprocess.run([sys.executable,HDPDA+'/put_picture.py','02',png]+['qip_'+s for s in secs],check=True)
