"""Render item pictures from the game's own models, one per Blender run (see CLAUDE.md "Rebuild").
blender.exe --background --python render_items.py -- <picture name>; writes <work>/render/items/<name>.png, used by sheet.py.
Name "masks": the silhouettes of all pictures in one light run, <work>/render/masks."""
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from blend_lib import *
D='dynamics/'; DEV=D+'devices/'; Q=D+'equipments/quest/'; MED=D+'equipments/medical/'; AM=D+'weapons/wpn_ammo/'; G=D+'weapons/wpn_grenades/'
def table(tex='crete/crete_beton_dirt_01',cam=(0,-2.3,2.3),at=(0,.02,.12),lens=50,tile=2.6,dark=1.,key=150):
    surface(tex,tile,dark=dark); world((.55,.62,.75),.35)
    light('AREA',(-2.2,1.2,3.2),key,1.2,(1,.95,.87)); light('AREA',(2.6,-2,2.2),key*.28,2,(.75,.85,1)); camera(cam,at,lens)
def suit(model,tex,pose,turn=0,frame=.4,x=0,z=1.5):   # turn: degrees, pose: a motion of stalker_scripts_animation.omf
    figure(model,[(pose,frame,(x,0,0))],rot=180+turn); surface(tex,2.2,wall=True,y=.9,dark=.9); world((.6,.66,.75),.5)
    light('AREA',(-1.6,-2.2,2.8),130,1,(1,.95,.88),(0,0,1.45)); light('AREA',(2.2,-1.5,1.6),35,1.5,(.75,.85,1),(0,0,1.45)); camera((0,-3.4,z+.06),(0,0,z),93)
def gauss(tex,rz,loc,size,**k): table(tex,**k); item(D+'weapons/wpn_gauss/wpn_gauss',loc,(0,90,rz),size)
def pda(): table('ston/ston_beton_pod_01',tile=3); item(DEV+'dev_pda/dev_pda',(0,.0,0),(0,0,38),1.55)
def money(): table('mtl/mtl_gar_pod_01',tile=3.2); [item(D+'money/money_'+n,l,(0,0,r),1.12,mirror=True) for n,l,r in(('1000',(.1,.2,0),-7),('5000',(-.04,-.14,.0),9))]
def case(): table('mtl/mtl_tubes3a',tile=3,cam=(0,-2.7,2)); item(D+'box/box_metall_01',(0,.05,0),(0,0,0),1.15)
def monolith(cam,at,lens,x=0):
    """The Monolith in a dark tiled hall: the game's crystal, lit blue from inside."""
    surface('tile/tile_white_01',3.4,wall=True,y=3.2,dark=.5); surface('grnd/grnd_dirt_dust_01',3,dark=.5); world((.1,.2,.35),.25); k=item('dynamics/anomaly/artefact_monolit',(x,0,-1.25),(0,0,20),4.6); tint(k,(.2,.6,1.),.95,1.5,3.2)
    light('AREA',(x,2.2,2.6),150,1.6,(.25,.6,1),(x,3.2,1.8)); light('AREA',(x-3,-2.6,2.5),160,1.5,(.35,.65,1),(x,0,1.6)); light('AREA',(x+2.6,-1.5,3),90,1,(.5,.8,1),(x,0,1.6)); camera(cam,at,lens)
def lab_door():
    surface('crete/crete_beton_dirt_01',3,wall=True,y=.15,dark=.5); item('dynamics/door/door_katakomb_big_2',(-.25,0,0),(0,0,0),2.3); item('dynamics/door/codedoor_key',(-1.95,0,.95),(0,0,0),.75); world((.5,.6,.75),.3); light('AREA',(-2.6,-2.6,3),190,1,(1,.93,.82),(-.4,0,1.2)); camera((.35,-5.2,1.35),(.35,0,1.2),52)
def secret():
    table('wood/wood_table_01',tile=3,cam=(0,-1.5,2.5),at=(0,.02,.05),dark=.55); f=TEX+'x_files_secret.png'   # tools/stamp.py
    for l,r,s in(((1.0,.35,0),8,1.6),((-.12,-.02,.08),-20,1.75)): tint(item(Q+'notes_document_case_3',l,(0,0,r),s),(1,1,1),0,1,0,f)
S={
'Gauss_pushka':lambda:gauss('mtl/mtl_floor_plate_03',84,(-.12,.05,0),2.5,cam=(0,-1.2,2.6)),
'Izdelie_N62':lambda:gauss('ston/ston_stena_pod_03',110,(0,0,0),2.2,cam=(0,-1.8,2.1)),
'Neizvestnoe_oruzhie':lambda:gauss('mtl/mtl_sarcofag',60,(-.1,0,0),3,cam=(.2,-1.8,1.9)),
'Instrumenti':lambda:(table('ston/ston_stena_pod_09',tile=3.2),item(Q+'box_toolkit_2',(0,.05,0),(0,0,12),1.75)),
'Istoriya_dolga':pda,
'Lager_naemnikov':lambda:(table('grnd/grnd_dirt_dust_01',cam=(0,-2.4,2.4),at=(0,.1,.25)),item(Q+'notebook',(0,.1,0),(0,0,-22),1.5)),
'Pripasi':lambda:(table('wood/wood_table_01',at=(0,.1,.2)),item(DEV+'dev_tushonka/dev_tushonka',(-.28,.5,0),(0,0,0),.62),item(DEV+'dev_conserv/dev_conserv',(.3,.42,0),(0,0,10),.55),item(DEV+'dev_bred/dev_bred',(-.62,-.1,0),(0,0,-35),.85),item(DEV+'dev_kolbasa/dev_kolbasa',(.05,-.18,0),(0,0,65),.75),item(DEV+'dev_sausage/dev_sausage',(.62,-.12,0),(0,0,115),.75)),
'Radiotechnika':lambda:(table('mtl/mtl_pod_green',tile=2.2,at=(0,.08,.2)),item(D+'equipments/trade/radio',(-.4,.28,0),(0,0,12),1.0),item(Q+'materials_wire',(.55,.3,0),(0,0,0),.62),item(Q+'materials_textolite',(.25,-.35,0),(0,0,-12),.8)),
'D_Ohotnik_na_mutantov':lambda:(table('mtl/mtl_floor_plate_01',tile=1.7),item(AM+'ammo_545x39_fmj',(-.5,.22,0),(0,0,14),.85),item(AM+'ammo_12x70_buck',(.5,.25,0),(0,0,-10),.85),item(AM+'ammo_9x18_fmj',(-.28,-.38,0),(0,0,-8),.72),item(G+'wpn_f1',(.5,-.35,0),(90,0,20),.5)),
'D_Sisshik':lambda:(table('tile/tile_white_01',tile=3),item(DEV+'dev_aptechka/dev_aptechka_low',(-.5,.18,0),(0,0,12),.85),item(DEV+'dev_aptechka/dev_aptechka_high',(.45,.25,0),(0,0,-10),.85),item(DEV+'dev_bandage/dev_bandage',(0,-.42,0),(0,0,8),.6),item(DEV+'dev_antirad/dev_antirad',(.72,-.38,0),(0,0,25),.42)),
'Pered_zadaniyami_voennih':lambda:(table('mtl/mtl_rja_blue'),item(DEV+'dev_aptechka/dev_aptechka_mid',(.5,.2,0),(0,0,-12),.85),item(AM+'ammo_545x39_fmj',(-.45,.28,0),(0,0,10),.9),item(AM+'ammo_9x39_ap',(-.3,-.35,0),(0,0,-10),.75),item(G+'wpn_rgd5',(.45,-.42,0),(90,0,-20),.42)),
'D_Vipolnil_2_zadaniya_dlya_Dolga':lambda:suit('stalker_dolg/stalker_dolg_2','mtl/mtl_stena_ch_08','cut_scene_idle_0',-16),
'D_Vipolnil_4_zadaniya_dlya_Dolga':lambda:suit('stalker_dolg/stalker_dolg_3','briks/briks_big_01','cut_scene_idle_0',22,.2,z=1.55),
'D_Vipolnil_2_zadaniya_dlya_Swobodi':lambda:suit('stalker_freedom/stalker_freedom_2','mtl/mtl_stena_ch_06','cut_scene_idle_0',18,.75),
'D_Vipolnil_4_zadaniya_dlya_Swobodi':lambda:suit('stalker_freedom/stalker_freedom_3','ston/ston_stena_ch','cut_scene_idle_0',-24,.6,z=1.55),
'Dengi':money,'Predmet':case,
'Sklad_dolga':lambda:(table('ston/ston_wallshuba_iov',key=190),item(G+'wpn_f1',(-.5,.05,0),(80,0,-25),.75),item(G+'wpn_f1',(.12,.3,0),(80,0,35),.75),item(G+'wpn_rgd5',(.55,-.15,0),(80,0,-40),.72)),
'PD_RagAndBone':lambda:(table('grnd/grnd_dry_gr',tile=2,at=(0,.05,.3),key=220),item(DEV+'dev_rukzak/dev_rukzak',(0,.1,0),(35,0,8),1.35)),
'swiss_knife':lambda:(table('mtl/mtl_fence_01',tile=1),item(D+'equipments/trade/swiss',(0,.05,0),(0,0,18),1.55)),
'leatherman_tool':lambda:(table('mtl/mtl_steps1',tile=1.8),item(D+'workshop_room/awr_leatherman',(0,.05,0),(0,0,-14),1.45)),
'Krazha':lambda:(table('ston/ston_br2_iov',tile=2.4,cam=(0,-2.7,1.9),at=(0,0,.28)),item(D+'equipments/blue_box',(0,.05,0),(0,0,-20),1.6)),
'stash20':lambda:(table('grnd/grnd_dry_gr',tile=2,cam=(0,-2.5,2.5),at=(0,0,.22),key=200),item(DEV+'dev_rukzak/dev_rukzak',(0,-.05,-.03),(8,90,112),1.12)),
'find_case3':lambda:(table('mtl/mtl_fence_01',tile=1.3,cam=(0,-2.3,1.9),at=(0,0,.2),dark=.2,key=210),tint(item(D+'equipments/case',(0,.03,0),(0,0,-30),1.6),(.22,.52,1.),.93,2.6)),
# task pictures Expand marked (1.2.2)
'sar_monolith':lambda:monolith((-1.0,-7.6,1.3),(.5,0,1.7),48),
'sar_monolith_destroy':lambda:monolith((1.8,-6.2,.6),(.45,0,1.95),44),
'sar_secret_lab':lab_door,
'bar_darklab_documents':secret,
'find_item':lambda:(table('wood/wood_table_01',tile=3,cam=(0,-2.6,1.9),at=(0,.02,.34)),item(D+'equipments/documents_7',(-.42,-.12,0),(0,0,12),1.3),tint(item(D+'equipments/case',(.1,.02,.17),(0,0,28),1.5),(.5,1.05,1.0),.85,2.2),item(D+'equipments/trade/hammer',(.12,.05,.6),(0,0,-24),.95)),
'tutorial_help_wounded':lambda:(table('mtl/mtl_floor_plate_01',tile=2.6,cam=(0,-1.9,2.1),at=(0,0,.1),dark=.35),light('AREA',(-2.5,1.5,1.2),150,1,(.7,.35,.65)),item(DEV+'dev_flash_2/dev_flash_2',(.05,.0,0),(0,0,-62),1.5)),
}
if __name__=='__main__':
    n=sys.argv[sys.argv.index('--')+1]; os.makedirs(WORK+'masks',exist_ok=True); os.makedirs(WORK+'items',exist_ok=True)
    if n=='masks':   # item silhouettes for style.py: no background, 8 samples, light
        for n in sys.argv[sys.argv.index('masks')+1:] or S:
            reset(); S[n](); s=bpy.context.scene; s.cycles.samples=8; s.cycles.max_bounces=0; s.render.film_transparent=True; s.render.image_settings.color_mode='RGBA'
            for o in [o for o in bpy.data.objects if o.type=='MESH' and o.name.startswith('Plane')]: bpy.data.objects.remove(o)
            render(WORK+f'masks/{n}.png',664,376)
    else: reset(); S[n](); render(WORK+f'items/{n}.png',664,376)
