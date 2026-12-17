from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

from preview_fe_pda_assets import approved_assets


WORKSPACE = Path(__file__).resolve().parents[4]
SECTIONS = (('device_pda_0',), ('device_pda_1', 'itm_pda_common'),
            ('device_pda_2', 'itm_pda_uncommon'), ('device_pda_3', 'itm_pda_rare'),
            ('device_pda_4',), ('device_pda_getac',), ('device_pda_milspec',),
            ('device_pda_new',))
LTX = 'mod_system_zzzzzzzz_expand_fe_pda_icon_scale.ltx'
ATLAS = 'expand_fe_pda_hd.dds'


def generate():
    board = Image.new('RGBA',(1768,350),'#212725')
    draw = ImageDraw.Draw(board)
    font = ImageFont.truetype('C:/Windows/Fonts/segoeui.ttf',18)
    heading = ImageFont.truetype('C:/Windows/Fonts/seguisb.ttf',23)
    draw.text((21,14),'Fatal Error PDA icons — rendered set',font=heading,fill='#e8ece5')
    for i,label in enumerate(('h1930','h1945','X51v','Archer','MilDEF','GETAC','Advantech','Kulon')):
        draw.text((174+i*208,54),label,font=font,anchor='mt',fill='#dce7dc')
    for layout, sprites, badges in approved_assets():
        cell_width, height = sprites[0].size
        atlas_width = 1024 if layout == 1 else 2048
        assert cell_width == 100*layout and height == 100
        lines = ['; HD PDA artwork for HD Inventory Icons Framework.']
        for i, sections in enumerate(SECTIONS):
            for name in sections:
                lines.extend(('', f'![{name}]', r'icons_texture = ui\actor_items\expand_fe_pda_hd',
                              'inv_grid_scale = 2', f'inv_grid_width = {2*layout}',
                              'inv_grid_height = 2', f'inv_grid_x = {2*layout*i}', 'inv_grid_y = 0'))
        config = ('\r\n'.join(lines) + '\r\n').encode('ascii')
        for variant, project in enumerate(('fatal-error-patches-and-improvements', 'fatal-error-pda-tier-icons')):
            atlas = Image.new('RGBA', (atlas_width, 128))
            for i, sprite in enumerate(sprites):
                cell = sprite.copy()
                if variant:
                    badge = badges[i]
                    inset = 1 if layout == 1 else 4
                    bottom = 2 if i >= 5 else 4
                    cell.alpha_composite(badge, (cell.width-badge.width-inset*2, cell.height-badge.height-bottom*2))
                    y=82+(layout-1)*125
                    x=74+i*208+(200-cell_width)//2
                    draw.rounded_rectangle((x-1,y-1,x+cell_width+1,y+101),radius=6,fill='#313a34',outline='#49564c')
                    board.alpha_composite(cell,(x,y))
                atlas.alpha_composite(cell, (i*cell_width,0))
            src = WORKSPACE/'reports'/'fe-pda-icons'/project  # old mod layout (01-04, 2x1); copy into parts 81-84, 92-95 by hand
            folder = (src if layout == 1 else src/'2x1')/'gamedata'
            config_dir = folder/'configs'
            textures = folder/'textures/ui/actor_items'
            config_dir.mkdir(parents=True, exist_ok=True)
            textures.mkdir(parents=True, exist_ok=True)
            (config_dir/LTX).write_bytes(config)
            # Legacy uncompressed RGBA DDS preserves the approved pixels and alpha.
            atlas.save(textures/ATLAS)
            assert Image.open(textures/ATLAS).convert('RGBA').tobytes() == atlas.tobytes()
        draw.text((21,82+(layout-1)*125+37),f'{layout}×1',font=heading,fill='#d6e1d7')
    board.convert('RGB').save(WORKSPACE/'reports/fatal-error-pda-final-textured-preview.png')


if __name__ == '__main__':
    generate()
