from build_hd_sets import *
from PIL import ImageDraw,ImageFont
def get(res,mode,name,layout='Default'):
    rel=Path('ui' if name=='ui_global_map' else 'map')/(name+'.dds')
    p=out/f'{res} - {layout} - {mode}'/'gamedata/textures'/rel
    return Image.open(p if res else (redux if layout=='Redux' and name=='map_y04_pole' else base/rel))
def show(title,name,box,cols,wh):
    w,h=wh
    board=Image.new('RGB',(w*len(cols)+12*(len(cols)+1),h+62),'#14191b')
    for i,(label,res,mode) in enumerate(cols):
        im=get(res,mode,name)
        k=im.width//get('','',name).width
        patch=im.crop(tuple(v*k for v in box)).resize(wh,Image.Resampling.LANCZOS)
        x=12+(w+12)*i
        board.paste(patch,(x,50),patch)
        ImageDraw.Draw(board).text((x,9),label,font=ImageFont.truetype('segoeuib.ttf',20),fill='#eeeada')
    board.save(out/(title+'.png'))
if __name__=='__main__':
    show('Roof','map_l09_deadcity',(972,948,1132,1088),[('Original 358','',''),('Light','Light','Clear'),('Sharp','Sharp','Clear')],(400,350))
    cols=[('Clear','Sharp','Clear'),('Clouds','Sharp','Clouds')]
    show('Boundary','map_l09_deadcity',(350,770,950,1220),cols,(600,450))
    show('Clouds','ui_global_map',(1480,2480,2760,3440),cols,(640,480))

def audit():
    import hashlib,csv
    names=sorted(p.stem for p in (grey/'map').glob('*.dds'))+['ui_global_map']
    seen={}
    results=[]
    overview=Image.new('RGB',(6*210,5*230),'#14191b')
    for layout in ['Default','Redux']:
        for name in names:
            source=get('','',name,layout)
            w,h=source.size
            k=2 if name=='ui_global_map' or (max(w,h)<4096 and not name.startswith('map_aes')) else 1
            for res,scale in [('Light',1),('Sharp',k)]:
                for mode in ['Clear','Clouds']:
                    im=get(res,mode,name,layout)
                    assert im.size==(w*scale,h*scale)
                    assert Path(im.filename).stat().st_size==148+im.width*im.height
                    with open(im.filename,'rb') as f:
                        header=f.read(148)
                        assert header[84:88]==b'DX10' and int.from_bytes(header[128:132],'little')==98
                        f.seek(0)
                        digest=hashlib.file_digest(f,'sha256').hexdigest()
                    ident=(name,layout if name=='map_y04_pole' else '',scale,mode if name in clouds else '')
                    if ident in seen:
                        assert digest==seen[ident], im.filename
                        continue
                    seen[ident]=digest
                    previous=out.with_name('HD-Map-0.2.1')/Path(im.filename).relative_to(out)
                    if previous.is_file():
                        with previous.open('rb') as f:
                            assert digest!=hashlib.file_digest(f,'sha256').hexdigest(), im.filename
                    a=np.asarray(im)
                    # Compare luminance jumps across processing joins to adjacent scanlines.
                    ratios=[]
                    for j in range(256*scale,a.shape[0],256*scale):
                        band=a[j-6:j+6]
                        l=cv.cvtColor(band,cv.COLOR_RGBA2GRAY).astype('f')
                        jump=np.abs(np.diff(l,axis=0))*(band[1:,:,3]>192)
                        energy=jump.mean(1)
                        ratios.append((energy[5]+1)/(np.median(energy)+1))
                    if name!='ui_global_map' and res=='Sharp' and mode=='Clear':
                        i=names.index(name) if layout=='Default' else 25
                        x,y=i%6*210,i//6*230
                        tile=im.resize((200,200))
                        overview.paste(tile,(x,y),tile)
                        ImageDraw.Draw(overview).text((x,y+201),name if layout=='Default' else 'Redux',fill='white')
                    # Detect exact copies of textured 32x32 blocks at different coordinates.
                    # BC7 stores 16 bytes per 4x4 pixel block. Ignore flats and transparent borders.
                    tiles={}
                    repeats=0
                    with open(im.filename,'rb') as f:
                        f.seek(148)
                        for row in range(0,im.height,32):
                            line=np.frombuffer(f.read(32*im.width),np.uint8).reshape(8,-1,128)
                            pixels=a[row:row+32,::4]
                            opaque=pixels[:,:,3].reshape(32,-1,8).min((0,2))>235
                            luma=pixels[:,:,1].reshape(32,-1,8)
                            busy=(np.ptp(luma,axis=(0,2))>25)&opaque
                            for col in np.flatnonzero(busy):
                                code=hash(line[:,col].tobytes())
                                if code in tiles: repeats+=1
                                tiles[code]=(row,col)
                    results.append([*ident,im.width,im.height,round(float(max(ratios)),3),repeats,digest])
                    del a,band,im
            del source
    assert len(set(seen.values()))==len(seen)
    with open(out/'audit.csv','w',newline='') as f:
        writer=csv.writer(f)
        writer.writerow(['map','layout','scale','weather','width','height','max_strip_ratio','repeat_blocks','sha256'])
        writer.writerows(results)
    overview.save(out/'Locations.png')
    print(len(results),sorted(results,key=lambda x:-x[-3])[:3])



def compare_approved():
    from compare_light import cases,dest,w,h
    proof=Image.open(dest/'proof.dds')
    for i,(label,name,x,y) in enumerate(cases):
        control=np.asarray(proof.crop((w,i*h,2*w,(i+1)*h)))
        with get('Light','Clear',name) as im:
            candidate=np.asarray(im.crop((x,y,x+w,y+h)))
        d=cv.absdiff(control,candidate)
        print(label,'different pixels',np.count_nonzero(d.max(axis=2)),'max',d.max(),flush=True)
        assert not d.any(),name

def inspect_layouts():
    expected={f'{size} - {layout} - {weather}' for size in ('Light','Sharp')
              for layout in ('Default','Redux') for weather in ('Clear','Clouds')}
    assert {p.name for p in out.glob('* - *') if p.is_dir()}==expected
    for folder in sorted(expected):
        files=list((out/folder).rglob('*.dds'))
        assert len(files)==26,folder
        print(folder,len(files),round(sum(p.stat().st_size for p in files)/2**20,2),'MiB')
    sheet=Image.new('RGB',(1248,790),'#14191b')
    draw=ImageDraw.Draw(sheet)
    for row,layout in enumerate(['Default','Redux']):
        for col,res in enumerate(['Light','Sharp']):
            k=col+1
            x,y=12+618*col,8+row*390
            draw.text((x,y),layout+' Meadow    /    '+res,font=ImageFont.truetype('segoeuib.ttf',20),fill='#eeeada')
            with get(res,'Clear','map_y04_pole',layout) as im:
                crop=im.crop(tuple(i*k for i in (896,432,1496,772))).resize((600,340),Image.Resampling.LANCZOS)
                sheet.paste(crop,(x,y+36),crop)
    sheet.save(out/'Meadow.png')
if __name__=='__main__':
    inspect_layouts()
    compare_approved()
    audit()
