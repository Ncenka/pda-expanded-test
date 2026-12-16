"""4x Real-ESRGAN copies of the artefact and item textures (staged by stage_batch.py) in reports/pda-items/gd/textures_hd/;
batch.py uses them instead of the game's. python upscale_af.py"""
import os,re,json,glob,shutil,subprocess
from PIL import Image
HERE=os.path.dirname(os.path.abspath(__file__)); ROOT=os.path.abspath(HERE+'/../../../..'); GD=ROOT+'/reports/pda-items/gd/'
ESR=ROOT+'/external/realesrgan/'; IN=GD+'textures_hd_in/'; OUT=GD+'textures_hd/'
os.makedirs(IN,exist_ok=True); os.makedirs(OUT,exist_ok=True)
every={**json.load(open(HERE+'/visuals.json')),**json.load(open(HERE+'/item_visuals.json'))}
for sec,v in every.items():
    if sec.startswith(('wpn_','hide_')): continue
    d=open(GD+'meshes/%s.ogf'%v.replace('\\','/').removesuffix('.ogf'),'rb').read()
    for n in re.findall(rb'([A-Za-z0-9_\-]+(?:\\[A-Za-z0-9_\-#. ]+)+)\x00',d):
        n=n.decode().replace('\\','/'); src=GD+'textures/'+n+'.dds'; name=os.path.basename(n)+'.png'
        if os.path.exists(src) and not os.path.exists(OUT+name):
            i=Image.open(src).convert('RGBA'); a=i.getchannel('A')
            (i if a.getextrema()[0]<255 else i.convert('RGB')).save(IN+name)
if os.listdir(IN):
    subprocess.run([ESR+'realesrgan-ncnn-vulkan.exe','-i',IN,'-o',OUT,'-n','realesrgan-x4plus','-s','4','-m',ESR+'models'],check=True,capture_output=True)
shutil.rmtree(IN); print(len(glob.glob(OUT+'*.png')),'textures')
