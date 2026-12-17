"""Render only small, aligned Light crops. Compare the decoded BC7 control to shipped preview pixels."""
from build_hd_sets import root,tex,restore,Image,np,cv,blur,tone,subprocess
from PIL import ImageDraw,ImageFont
reports=root/'reports'
dest=reports/'HD-Map-0.2.3-samples'
dest.mkdir(exist_ok=True)
w,h,p=384,288,40
cases=[
 ('Dead City   /   Roof and courtyard','map_l09_deadcity',880,868),
 ('Red Forest   /   Tree canopy','map_red_forest',1032,732),
 ('Yantar   /   Industrial buildings','map_l08_yantar',512,544),
 ('Army Warehouses   /   Road junction','map_l07_military',1144,572),
 ('Between Red Forest and Radar   /   Global terrain','ui_global_map',1584,3304),
 ('Default Meadow   /   Factory yard','map_y04_pole',944,480)]
labels=['A    Current','B    Refined','C    Enhanced']

def render():
    rows=[]
    controls=[]
    for title,n,x,y in cases:
        v='0.2.2-preview' if n=='map_l09_deadcity' else '0.2.0'
        layout='Default'
        folder='ui' if n.startswith('ui') else 'map'
        raw=reports/f'HD-Map-{v}'/'work'/(n+'.png')
        dd=reports/('HD-Map-0.2.2-preview' if n=='map_l09_deadcity' else 'HD-Map-0.2.1')/f'Light - {layout} - Clear'/'gamedata/textures'/folder/(n+'.dds')
        with Image.open(raw) as im,Image.open(dd) as d:
            assert im.size==d.size
            src=np.array(im.crop((x-p,y-p,x+w+p,y+h+p)))
            controls.append(np.array(d.crop((x,y,x+w,y+h))))
        rows.append(np.hstack([restore(src,i,n=='map_l09_deadcity',x-p,y-p)[p:-p,p:-p] for i in range(3)]))
    Image.fromarray(np.vstack(rows)).save(dest/'proof.png')
    subprocess.run([str(tex),'-nologo','-y','-f','BC7_UNORM','-m','1','-sepalpha','-o',str(dest),str(dest/'proof.png')],check=True)
    atlas=Image.open(dest/'proof.dds').convert('RGBA')
    for i,ref in enumerate(controls):
        tile=np.array(atlas.crop((0,i*h,w,i*h+h)))
        assert np.array_equal(tile,ref),cases[i][0]
        print(cases[i][0],np.max(cv.absdiff(tile,ref)),ref[:,:,3].min())
    font=ImageFont.truetype('segoeuib.ttf',21)
    small=ImageFont.truetype('segoeui.ttf',19)
    for page in range(2):
        sheet=Image.new('RGB',(w*3+48,58+3*(h+46)),'#14191b')
        d=ImageDraw.Draw(sheet)
        for col,label in enumerate(labels):
            d.text((12+(w+12)*col,10),label,font=font,fill='#eeeada')
        for j in range(3):
            i=j+page*3
            y=48+j*(h+46)
            d.text((12,y),cases[i][0],font=small,fill='#b5c5ad')
            for col in range(3):
                tile=atlas.crop((col*w,i*h,(col+1)*w,(i+1)*h))
                sheet.paste(tile,(12+(w+12)*col,y+34),tile)
        sheet.save(dest/f'comparison-{page+1}.png')
    atlas.convert('RGB').save(dest/'native.png')
    options=''.join(f'<option>{row[0]}</option>' for row in cases)
    page="""<!doctype html><meta charset=utf-8><title>GAMMA • Light map comparison</title>
<style>body{background:#14191b;color:#eeeada;font:17px Segoe UI,sans-serif;margin:4vh auto;width:min(96%,820px)}button,select{font:inherit;color:inherit;background:#293131;padding:.48em .8em;border:0;border-radius:5px;cursor:pointer;margin:4px 4px 8px 0}button.on{background:#b5c5ad;color:#101516}canvas{display:block;margin:16px 0;max-width:100%;image-rendering:pixelated}p{color:#b5c5ad}h2{font-weight:500}</style>
<h2>GAMMA &nbsp; / &nbsp; Light map comparison</h2>
<select id="where">OPTIONS</select><br>
<button>A · Current</button><button>B · Refined</button><button>C · Enhanced</button>
<select id="zoom"><option value="1">100%</option><option value="2">200%</option></select>
<canvas width="384" height="288"></canvas><p>Press A, B or C to compare the same view. Use 200% to inspect individual pixels.</p>
<script>
const loc=document.querySelector('#where'), zoom=document.querySelector('#zoom'), canvas=document.querySelector('canvas'),buttons=[...document.querySelectorAll('button')],img=new Image();
let index=0;
function draw(){
canvas.style.width=(384*zoom.value)+'px';
canvas.getContext('2d').drawImage(img,index*384,loc.selectedIndex*288,384,288,0,0,384,288);
buttons.forEach((b,i)=>b.classList.toggle('on',i===index))}
buttons.forEach((b,i)=>b.onclick=()=>{index=i;draw()});
document.onkeydown=e=>{if(e.ctrlKey||e.metaKey||e.altKey)return;const i=['a','b','c'].indexOf(e.key.toLowerCase());if(i>=0){e.preventDefault();buttons[i].click()}};
loc.onchange=zoom.onchange=img.onload=draw;img.src='native.png';</script>"""
    (dest/'compare.html').write_text(page.replace('OPTIONS',options),encoding='utf-8')

if __name__=='__main__': render()



