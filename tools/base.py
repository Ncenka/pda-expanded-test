"""Old (upscaled / rendered) base pictures at 664x376 for the touch-ups in marked2.py."""
from sheet import *
def base(k):
    v=man[k]; f=COMP+k+'.png'
    if os.path.exists(f) and k in OLDCOMP: return cv2.imread(f)
    f=rendered(k)
    if f:
        o=cv2.imread(f); src=cv2.imread(f"in/{v['n']}.png")[16:-16,16:-16]; mask=cv2.imread(f.replace('/items/','/masks/'),-1)[...,3]/255.
        return paint(o,src,mask,TINT.get(k,.45),1.45)
    return cv2.resize(cv2.imread(f"out/{v['n']}.png")[64:-64,64:-64],(664,376),interpolation=cv2.INTER_AREA)
OLDCOMP={'ui_inGame2_Put_na_plato'}
def grid(i,step=50):
    i=i.copy()
    for x in range(0,i.shape[1],step): cv2.line(i,(x,0),(x,i.shape[0]),(0,255,255),1); cv2.putText(i,str(x),(x+2,10),0,.35,(0,255,255),1)
    for y in range(0,i.shape[0],step): cv2.line(i,(0,y),(i.shape[1],y),(0,255,255),1); cv2.putText(i,str(y),(2,y-2),0,.35,(0,255,255),1)
    return i
if __name__=='__main__':
    ks=sys.argv[1:]; sys.argv=sys.argv[:1]
    for k in ks: cv2.imwrite('F:/Claude Code/reports/pda-hd/b_'+k+'.png',grid(base('ui_inGame2_'+k if not k.startswith('ui_') else k)))
