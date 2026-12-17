from importlib.util import module_from_spec, spec_from_file_location
from pathlib import Path

from PIL import Image,ImageEnhance


spec = spec_from_file_location('approved_pda_preview', Path(__file__).with_name('preview-fe-pda-original-art.py'))
preview = module_from_spec(spec)
spec.loader.exec_module(preview)


def fit_render(render, layout):
    angle={1:-36,2:-90}[layout]
    render=ImageEnhance.Brightness(render).enhance(1.2)
    render=render.rotate(angle,Image.Resampling.BICUBIC,expand=True)
    render=render.crop(render.getbbox())
    target_width,target_height=(50*layout-(4 if layout==1 else 5))*3,46*3
    render.thumbnail((target_width,target_height),Image.Resampling.LANCZOS)
    tile=Image.new('RGBA',(50*layout*3,50*3))
    tile.alpha_composite(render,((tile.width-render.width)//2,(tile.height-render.height)//2))
    return tile.resize((100*layout,100),Image.Resampling.LANCZOS)


def approved_assets():
    g = Image.open(preview.GRIP).convert('RGBA')
    badges = [preview.downsample(preview.dash()), preview.grip_arrow(g,34,82), preview.grip_arrow(g,32,77),
              preview.grip_arrow(g,30,71), preview.downsample(preview.gold_arrows(4)), preview.downsample(preview.star()),
              preview.downsample(preview.upgraded_star()), preview.downsample(preview.vortex())]
    renders = Path(__file__).with_name('fe-pda-renders')
    devices = [Image.open(renders/('4-textured.png' if i==4 else f'{i}.png')).convert('RGBA') for i in range(8)]
    for layout in (1,2):
        sprites = [fit_render(render,layout) for render in devices]
        yield layout, sprites, badges
