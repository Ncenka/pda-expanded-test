"""Contact sheet of renders: python contact.py <out.png> <prefix> [columns]."""
import sys,glob,os,cv2,numpy as np
W='/'.join(os.path.dirname(os.path.abspath(__file__)).split(os.sep)[:-3])+'/reports/pda-items/'
fs=[f for f in sorted(glob.glob(W+'out/'+sys.argv[2]+'*.png')) if not f.endswith(('_mask.png','_item.png'))]
c=int(sys.argv[3]) if len(sys.argv)>3 else 6; cells=[]
for f in fs:
    a=cv2.resize(cv2.imread(f),(332,188)); n=os.path.basename(f)[len(sys.argv[2]):-4]
    cv2.putText(a,n[:34],(4,14),0,.45,(0,0,0),3); cv2.putText(a,n[:34],(4,14),0,.45,(255,255,255),1); cells.append(a)
cells+=[np.zeros_like(cells[0])]*(-len(cells)%c)
cv2.imwrite(W+sys.argv[1],np.vstack([np.hstack(cells[i:i+c]) for i in range(0,len(cells),c)])); print(len(fs))
