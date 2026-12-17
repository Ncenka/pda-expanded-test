from math import cos, pi, sin
from pathlib import Path

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = Path('D:/Gamma Files/Mods/fatal-error-1796test/fomod')
GRIP = Path("F:/GAMMA/mods/Kos' GRIP v1.6 (GAMMA Remastered Icon Pack)/gamedata/textures/ui/ui_GRIP_devices.dds")
OUT = Path('reports/fatal-error-pda-detailed-preview.png')
COMPARE = Path('reports/fatal-error-pda-detail-comparison.png')
MODEL = Path('reports/FSRCNN_x4_conv.pb')
SUPERSAMPLE = 8
HD = 2
INK = '#080a10'
LABELS = ('h1930', 'h1945', 'X51v', 'Archer', 'MilDEF', 'GETAC', 'Advantech', 'Kulon')
COLUMNS = (0, 1, 2, 3, 5, 7, 4, 6)
COMPACT_GLASS = (
    ((28,4),(45,14),(24,39),(8,26)),
    ((28,5),(45,14),(23,41),(6,30)),
    ((27,4),(44,14),(22,43),(4,32)),
    ((28,7),(45,15),(24,41),(7,32)),
    ((28,5),(45,15),(26,38),(9,30)),
    ((28,6),(44,16),(22,40),(7,28)),
    ((28,9),(41,17),(25,35),(12,28)),
    ((30,6),(43,13),(29,31),(14,25)),
)
WIDE_GLASS = (
    ((29,13),(79,13),(84,40),(24,40)),
    ((22,10),(79,10),(86,39),(29,39)),
    ((17,8),(78,8),(85,38),(25,38)),
    ((17,8),(80,8),(88,40),(24,40)),
    ((25,9),(83,9),(90,38),(31,38)),
    ((26,8),(80,8),(80,39),(24,39)),
    ((33,10),(75,10),(80,34),(36,34)),
    ((36,8),(82,8),(89,33),(43,33)),
)
# Measured button centers and shapes on the original horizontal sprites.
# Format: center x/y, half-width/height, circular or rectangular.
WIDE_KEYS = (
    ((14,26,3.1,3.1,1),(16,18,1.2,1.25,1),(19,32,1.0,1.3,1),(18,21,1.0,1.1,1)),
    ((13,24,3.3,3.3,1),(11,16,1.2,1.0,0),(17,19,1.2,1.15,0),(19,31,1.3,1.0,0)),
    ((12.7,22,1.65,1.9,1),(14,28,1.15,1.65,0),(17,34,1.1,1.35,0)),
    ((13,24,1.3,1.35,1),(12,19,.85,1.1,0),(15,30,1.0,1.55,0)),
    tuple((x+(y-15)*.11,y,1.05,1.0,0) for y in (15,20,25,30,35) for x in (7,12,17)) + ((17.7,22,1.65,1.35,1),),
    ((18,22,2.1,2.1,1),(19,15,1.1,1.05,0),(18,28,1.1,1.05,0),(19,34,1.1,1.1,0)),
    ((22.7,21.1,4.15,4.6,1),(17,12,1.85,1.1,0),(21,30,2,1.05,0),(26,31,1.55,1.1,0)),
    ((24.5,20,2.85,2.85,1),(15,15,1.15,1.05,0),(18.8,31,1.25,1.0,0),(25.7,32,1.15,1.05,0)),
)


def blank(w, h):
    return Image.new('RGBA', (round(w * SUPERSAMPLE), round(h * SUPERSAMPLE)))


def pts(seq):
    return [(round(x * SUPERSAMPLE), round(y * SUPERSAMPLE)) for x, y in seq]


def line(draw, seq, color, width):
    draw.line(pts(seq), fill=color, width=round(width * SUPERSAMPLE), joint='curve')


def fill(draw, seq, color):
    draw.polygon(pts(seq), fill=color)


def rounded_stroke(draw, points, color, width):
    path = pts(points)
    diameter = round(width * SUPERSAMPLE)
    draw.line(path, fill=color, width=diameter)
    radius = diameter / 2
    for x, y in path:
        draw.ellipse((round(x-radius), round(y-radius), round(x+radius), round(y+radius)), fill=color)


def gold_arrows(count=1):
    # The GRIP dimensions set the silhouette. Draw each complete stroke so
    # the black contour is continuous through the apex and at the end caps.
    ratio = 13 / 20
    step = 6 * ratio
    im = blank(13, (13 + (count - 1) * 6) * ratio)
    d = ImageDraw.Draw(im)
    paths = [[(x * ratio, y * ratio + i * step)
              for x, y in ((3.25, 10.0), (10, 3.8), (16.75, 10.0))]
             for i in range(count)]
    for path in paths:
        rounded_stroke(d, path, INK, 5.15 * ratio)
    for path in paths:
        rounded_stroke(d, path, '#cb8f3d', 2.95 * ratio)
        rounded_stroke(d, [(x, y-.10) for x, y in path], '#ffd375', 2.08 * ratio)
    return im


def star():
    im = blank(18, 18)
    d = ImageDraw.Draw(im)
    center = (9, 8.85)
    points = [(center[0] + r*cos(i*pi/5-pi/2), center[1] + r*sin(i*pi/5-pi/2))
              for i in range(10) for r in (7.65 if i % 2 == 0 else 3.55,)]
    fill(d, points, '#d5963e')
    gold_facets = ('#fff2bd', '#fbd17b', '#ffe5a1', '#bc7533', '#f7c269',
                   '#9f5a2b', '#df9f45', '#ba7735', '#ffe39a', '#e6a54d')
    for i, color in enumerate(gold_facets):
        fill(d, (center, points[i], points[(i+1) % 10]), color)
    line(d, points + points[:1], INK, .95)
    return im


def upgraded_star():
    im = blank(18, 23)
    im.alpha_composite(star(), (0, 5 * SUPERSAMPLE))
    arrow = gold_arrows()
    im.alpha_composite(arrow, ((im.width - arrow.width) // 2, 0))
    return im


def vortex():
    im = blank(19, 19)
    d = ImageDraw.Draw(im)
    center = (9.5, 9.5)
    # Close the full orbit and leave clearance around the inner spiral arms.
    orbit = []
    for n in range(120):
        a = 2*pi*n/120
        u, v = 8.0*cos(a), 6.65*sin(a)
        orbit.append((center[0] + u*.82 - v*.57, center[1] + u*.57 + v*.82))
    orbit.append(orbit[0])
    line(d, orbit, INK, 2.40)
    line(d, orbit, '#a987ee', 1.05)
    for bias in (0, pi):
        arm = []
        for j in range(36):
            f = j / 35
            a = bias + (30 + 185*f) * pi / 180
            r = 5.0 - 4.05 * f
            arm.append((center[0] + r*cos(a), center[1] + r*sin(a)))
        line(d, arm, INK, 3.45)
        line(d, arm, '#af7afd', 1.65)
        line(d, arm[14:], '#cef1ff', .90)
    d.ellipse(pts(((8.12, 8.12), (10.88, 10.88))), fill='#dffcff', outline='#292238', width=SUPERSAMPLE//2)
    return im


def dash():
    im = blank(11, 5)
    draw = ImageDraw.Draw(im)
    draw.rounded_rectangle(pts(((.3, 1.1), (10.7, 4.25))), radius=SUPERSAMPLE, fill=INK)
    draw.rounded_rectangle(pts(((1.6, 1.95), (9.4, 3.3))), radius=SUPERSAMPLE//2, fill='#aab9ca')
    return im


def downsample(im):
    size = tuple(round(n * HD / SUPERSAMPLE) for n in im.size)
    return im.resize(size, Image.Resampling.LANCZOS)


def grip_arrow(atlas, col, top):
    x = col * 50
    region = atlas.crop((x + 76, top, x + 96, 96))
    return region.resize((13*HD, round(region.height*13*HD/region.width)), Image.Resampling.LANCZOS)


def sharpen(pda):
    pda = pda.resize((pda.width * HD, pda.height * HD), Image.Resampling.LANCZOS)
    opacity = pda.getchannel('A')
    crisp = pda.convert('RGB').filter(ImageFilter.UnsharpMask(radius=1.05, percent=62, threshold=4))
    crisp.putalpha(opacity)
    return crisp


def clean_art(sprite, *, network=None):
    scale = 4 if network is not None else HD
    rgba = np.asarray(sprite, dtype=np.uint8)
    opacity = rgba[..., 3]
    _, components, stats, _ = cv2.connectedComponentsWithStats((opacity >= 104).astype('u1'), 8)
    if len(stats) < 2:
        return sprite.resize((sprite.width*scale, sprite.height*scale), Image.Resampling.BICUBIC)

    main = (components == (1 + np.argmax(stats[1:, cv2.CC_STAT_AREA]))).astype('u1')
    envelope = cv2.dilate(main, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (5, 5)))
    alpha = (opacity * envelope).astype('f4') / 255

    # Extend the chassis colors into transparent pixels before filtering so
    # DDS matte colors cannot bleed into the anti-aliased silhouette.
    solid = (opacity >= 160) & (envelope != 0)
    if not solid.any():
        solid = main != 0
    nearest = cv2.distanceTransformWithLabels((~solid).astype('u1'), cv2.DIST_L2, 5,
                                               labelType=cv2.DIST_LABEL_PIXEL)[1]
    palette = np.zeros((nearest.max()+1, 3), dtype='u1')
    palette[nearest[solid]] = rgba[..., :3][solid]
    rgb = rgba[..., :3].copy()
    rgb[~solid] = palette[nearest[~solid]]
    y, cr, cb = cv2.split(cv2.cvtColor(rgb, cv2.COLOR_RGB2YCrCb))
    y = cv2.addWeighted(y, .52, cv2.bilateralFilter(y, 5, 19, 1.1), .48, 0)
    cr = cv2.addWeighted(cr, .30, cv2.bilateralFilter(cr, 5, 21, 1.6), .70, 0)
    cb = cv2.addWeighted(cb, .30, cv2.bilateralFilter(cb, 5, 21, 1.6), .70, 0)
    # Smooth only the partial coverage along the contour. This retains the
    # original footprint and avoids sharpening ringing at the outer edge.
    size = (sprite.width * scale, sprite.height * scale)
    alpha = cv2.resize(alpha, size, interpolation=cv2.INTER_CUBIC).clip(0, 1)
    alpha = cv2.GaussianBlur(alpha, (3, 3) if scale == 2 else (0, 0), .27 * scale)
    alpha = np.clip((alpha - .035) / .93, 0, 1)
    if network is None:
        colors = cv2.cvtColor(cv2.merge((y, cr, cb)), cv2.COLOR_YCrCb2RGB)
        colors = cv2.resize(colors, size, interpolation=cv2.INTER_CUBIC)
    else:
        colors = super_res_colors(network, y, cr, cb, size)
    return Image.fromarray(np.dstack((colors, np.round(alpha * 255).astype('u1'))))


def super_res_colors(network, y, cr, cb, size):
    # Run FSRCNN on luminance. OpenCV 5 cannot import this model's last
    # depth-to-space node, so apply its same channel-to-pixel shuffle here.
    pad = 10
    luma = cv2.copyMakeBorder(y, pad, pad, pad, pad, cv2.BORDER_REFLECT_101)
    network.setInput(luma[None, None].astype('f4') / 255)
    features = network.forward()[0]
    h,w = features.shape[1:]
    plane = features.reshape(4,4,h,w).transpose(2,0,3,1).reshape(h*4,w*4)
    luminance = (plane[pad*4:-pad*4,pad*4:-pad*4] + .467) * 255
    kernel = np.ones((3,3), dtype='u1')
    minimum = cv2.resize(cv2.erode(y,kernel), size).astype('f4')-4
    maximum = cv2.resize(cv2.dilate(y,kernel), size).astype('f4')+4
    bicubic = cv2.resize(y, size, interpolation=cv2.INTER_CUBIC)
    luminance = np.clip(luminance, minimum, maximum)
    luminance = np.round(np.clip(.86*luminance + .14*bicubic, 0, 255)).astype('u1')
    channels = (luminance, cv2.resize(cr,size,interpolation=cv2.INTER_CUBIC),
                cv2.resize(cb,size,interpolation=cv2.INTER_CUBIC))
    return cv2.cvtColor(cv2.merge(channels), cv2.COLOR_YCrCb2RGB)


def glass_frame(quad, width):
    scale = 4
    size = (50*scale,width*scale)
    layer = np.zeros((*size,4),dtype='u1')
    corners=np.asarray(quad,dtype='f4')*scale
    poly=(corners*16).astype('i4')
    mask=np.zeros(size,dtype='u1')
    cv2.fillConvexPoly(mask,poly,255,cv2.LINE_AA,shift=4)
    distance=cv2.distanceTransform((mask>=128).astype('u1'),cv2.DIST_L2,5)
    # Define a narrow inner seal and directional edge highlights from the
    # source screen corners; the original glass and bevel are still visible.
    seal=np.exp(-((distance-1.8)/1.0)**2) * (mask/255.)
    layer[..., :3]=(6,8,10)
    layer[..., 3]=np.round(66*seal).astype('u1')
    result=Image.fromarray(layer)
    accent=Image.new('RGBA',(size[1],size[0]))
    lines=ImageDraw.Draw(accent)
    midpoint=corners.mean(0)
    rim=(corners+(midpoint-corners)*.024).tolist()
    lines.line([tuple(rim[3]),tuple(rim[0]),tuple(rim[1])],fill=(134,148,155,88),width=2,joint='curve')
    lines.line([tuple(rim[1]),tuple(rim[2]),tuple(rim[3])],fill=(102,115,116,65),width=2,joint='curve')
    return Image.alpha_composite(result,accent)


def key_plate(wide, index):
    layer=Image.new('RGBA',wide.size)
    paint=ImageDraw.Draw(layer)
    colors=np.asarray(wide)
    for x,y,w,h,rounded in WIDE_KEYS[index]:
        cx,cy=round(x*4),round(y*4)
        ww,hh=round(w*4),round(h*4)
        rgba=colors[cy,cx]
        if rgba[3]<128:
            continue
        rgb=rgba[:3].astype('i4')
        light=tuple(np.minimum(rgb+38,220).tolist())+(142,)
        dark=tuple(np.maximum(rgb-26,8).tolist())+(154,)
        box=(cx-ww,cy-hh,cx+ww,cy+hh)
        if rounded:
            paint.arc(box,153,331,fill=light,width=2)
            paint.arc(box,330,511,fill=dark,width=2)
            if ww>=8 and hh>=8:
                paint.arc((box[0]+3,box[1]+3,box[2]-3,box[3]-3),25,160,fill=light,width=1)
        else:
            paint.line((box[0],box[3],box[0],box[1],box[2],box[1]),fill=light,width=1)
            paint.line((box[2],box[1],box[2],box[3],box[0],box[3]),fill=dark,width=1)
    return layer


def chassis_detail(art, source, quad, transform=None):
    # Transfer just the visible high-frequency material from the wider
    # original sprite, never its silhouette or base color.
    target=np.asarray(art,dtype='f4').copy()
    reference=np.asarray(source,dtype='f4')
    if transform is not None:
        reference=cv2.warpPerspective(reference,transform,art.size,flags=cv2.INTER_CUBIC)
    luma=cv2.cvtColor(reference[...,:3],cv2.COLOR_RGB2GRAY)
    high=luma-cv2.GaussianBlur(luma,(0,0),3.1)
    inner=cv2.erode((target[...,3]>224).astype('u1'),np.ones((5,5),dtype='u1'))
    inner*=cv2.erode((reference[...,3]>224).astype('u1'),np.ones((7,7),dtype='u1'))
    glass=np.zeros(inner.shape,dtype='u1')
    cv2.fillConvexPoly(glass,(np.asarray(quad)*4).astype('i4'),1)
    glass=cv2.dilate(glass,np.ones((7,7),dtype='u1'))
    strength=cv2.GaussianBlur((inner*(1-glass)).astype('f4'),(0,0),1.4)
    amount = .66 if transform is not None else .40
    target[...,:3] += (np.clip(high,-24,24)*strength*amount)[...,None]
    return Image.fromarray(np.round(np.clip(target,0,255)).astype('u1'))


def with_detail(art, wide, index, row):
    size=art.size
    keys=key_plate(wide,index)
    transform=None
    if row==0:
        original=np.asarray(WIDE_GLASS[index],dtype='f4')[[1,2,3,0]]*4
        target=np.asarray(COMPACT_GLASS[index],dtype='f4')*4
        transform=cv2.getPerspectiveTransform(original,target)
        rgba=np.asarray(keys,dtype='f4')/255
        rgba[...,:3]*=rgba[...,3:4]
        pixels=cv2.warpPerspective(rgba,transform,size,flags=cv2.INTER_LINEAR)
        np.divide(pixels[...,:3],pixels[...,3:4],out=pixels[...,:3],where=pixels[...,3:4]>1e-5)
        keys=Image.fromarray(np.round(np.clip(pixels,0,1)*255).astype('u1'))
    quad=(COMPACT_GLASS,WIDE_GLASS)[row][index]
    result=Image.alpha_composite(chassis_detail(art,wide,quad,transform),glass_frame(quad,size[0]//4))
    result=Image.alpha_composite(result,keys)
    result.putalpha(art.getchannel('A'))
    return result


def load_art(network):
    result=[]
    for r,opt in enumerate(sorted(ROOT.glob('*New PDA Icons*'))):
        fe=Image.open(opt/'gamedata/textures/ui/actor_items/ui_icon_pda.dds').convert('RGBA')
        w=50*(r+1)
        result.append([clean_art(fe.crop((col*w,0,(col+1)*w,50)),network=network) for col in COLUMNS])
    return result


def comparison(network):
    original=load_art(network)
    panel = Image.new('RGBA', (1216, 526), '#212725')
    draw = ImageDraw.Draw(panel)
    heading = ImageFont.truetype('C:/Windows/Fonts/seguisb.ttf', 24)
    label = ImageFont.truetype('C:/Windows/Fonts/segoeui.ttf', 19)
    draw.text((21, 14), 'Original sprites · 4× upscale and hardware detail pass', font=heading, fill='#e8ece5')
    for r, name in enumerate(('4× upscale','Detail pass')):
        y=76+216*r
        draw.text((22,y+83),name,font=label,fill='#d6e1d7')
        for i, index in enumerate((0, 2, 3, 6, 7)):
            tile=original[0][index]
            if r:
                tile=with_detail(tile,original[1][index],index,0)
            tile=tile.resize((190,190),Image.Resampling.LANCZOS)
            x=125+213*i
            draw.rounded_rectangle((x-1,y-1,x+191,y+191),radius=8,fill='#313a34',outline='#49564c')
            panel.alpha_composite(tile,(x,y))
            if r == 0:
                draw.text((x+95,57),LABELS[index],font=label,anchor='mm',fill='#dce7dc')
    panel.convert('RGB').save(COMPARE)


def preview(network):
    original=load_art(network)
    grip = Image.open(GRIP).convert('RGBA')
    badges = [downsample(dash()), grip_arrow(grip,34,82), grip_arrow(grip,32,77),
              grip_arrow(grip,30,71), downsample(gold_arrows(4)), downsample(star()),
              downsample(upgraded_star()), downsample(vortex())]
    board = Image.new('RGBA', (1768, 480), '#212725')
    draw = ImageDraw.Draw(board)
    heading = ImageFont.truetype('C:/Windows/Fonts/seguisb.ttf', 23)
    label = ImageFont.truetype('C:/Windows/Fonts/segoeui.ttf', 18)
    draw.text((21, 14), 'Fatal Error PDA icons', font=heading, fill='#e8ece5')
    for i, name in enumerate(LABELS):
        draw.text((174+i*208, 54), name, font=label, anchor='mt', fill='#dce7dc')
    for row in range(2):
        width = 50*(row+1)
        strip = Image.new('RGBA', (width * 4 * len(COLUMNS), 50 * 4))
        y=82+row*125
        draw.text((21, y+37), f'{row+1}×1', font=heading, fill='#d6e1d7')
        for i in range(len(COLUMNS)):
            x=74+i*208+(200-width*HD)//2
            high=with_detail(original[row][i],original[1][i],i,row)
            tile=high.resize((width*HD,50*HD),Image.Resampling.LANCZOS)
            badge=badges[i]
            inset=1 if row==0 else 4
            bottom = 2 if i >= 5 else 4
            high_badge=badge.resize((badge.width*2,badge.height*2),Image.Resampling.LANCZOS)
            high.alpha_composite(high_badge,(high.width-high_badge.width-inset*4,high.height-high_badge.height-bottom*4))
            strip.alpha_composite(high,(i*width*4,0))
            tile.alpha_composite(badge,(tile.width-badge.width-inset*HD,tile.height-badge.height-bottom*HD))
            draw.rounded_rectangle((x-1,y-1,x+tile.width+1,y+tile.height+1),radius=6, fill='#313a34',outline='#49564c')
            board.alpha_composite(tile,(x,y))
        strip.save(f'reports/fatal-error-pda-detailed-sprites-{row+1}x1.png')
    draw.text((21, 365), 'Badge close-ups', font=heading, fill='#dce7dc')
    for i in range(3,8):
        badge=badges[i]
        badge=badge.resize((badge.width*2,badge.height*2),Image.Resampling.LANCZOS)
        x=311+(i-3)*247
        draw.rounded_rectangle((x-60,336,x+60,426),radius=8,fill='#2a312e',outline='#49564c')
        board.alpha_composite(badge,(x-badge.width//2,381-badge.height//2))
        draw.text((x,440),LABELS[i],font=label,anchor='mt',fill='#dce7dc')
    board.convert('RGB').save(OUT)


if __name__ == '__main__':
    network = cv2.dnn.readNetFromTensorflow(np.frombuffer(MODEL.read_bytes(),'u1'))
    preview(network)
    comparison(network)
