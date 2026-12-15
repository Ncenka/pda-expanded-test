"""SECRET stamp on the game's file folder texture (item_x_files), for the scene bar_darklab_documents in render_items.py."""
from lib import *
from PIL import ImageDraw,ImageFont
K=4; im=Image.open(ROOT+'/external/unpacked/anomaly/textures/item/item_x_files.dds').convert('RGB'); im=im.resize((im.width*K,im.height*K),Image.LANCZOS)
s=Image.new('L',(560,190),0); d=ImageDraw.Draw(s); d.rectangle([8,8,551,181],outline=255,width=12); d.text((280,95),'SECRET',font=ImageFont.truetype('C:/Windows/Fonts/ariblk.ttf',116),fill=255,anchor='mm')
g=np.random.default_rng(4).random((24,70)).astype(np.float32); m=np.array(s).astype(np.float32)/255*np.clip(.35+1.1*cv2.resize(g,(560,190),interpolation=cv2.INTER_CUBIC),0,.85)
m=Image.fromarray((m*255).astype(np.uint8)).rotate(-90+6,expand=True,resample=Image.BICUBIC); im.paste((176,30,26),(70*K-m.width//2,287*K-m.height//2),m)
os.makedirs(WORK+'render/tex',exist_ok=True); im.save(WORK+'render/tex/x_files_secret.png')
