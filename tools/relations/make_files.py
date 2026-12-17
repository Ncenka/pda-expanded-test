# One-off writer for the first version's XML files (CRLF, cp1251 for Russian).
import os
root = os.path.join(os.path.dirname(__file__), "..", "..", "src", "35 PDA Relations Redesign", "gamedata", "configs")

def put(rel, text, enc="ascii"):
    with open(os.path.join(root, rel), "w", encoding=enc, newline="\r\n") as f:
        f.write(text)

def txt(tag, align, font="letterica16", h=16, extra=""):
    return (f'\t<{tag} x="0" y="0" width="70" height="{h}"{extra}>\n'
            f'\t\t<text font="{font}" align="{align}" r="190" g="192" b="190"/>\n\t</{tag}>\n')

def frame(tag, x, y, w, h):
    return (f'\t<{tag} x="{x}" y="{y}" width="{w}" height="{h}" stretch="1">\n'
            f'\t\t<texture>ui_inGame2_pda_buttons_background</texture>\n\t</{tag}>\n')

xml = "<w>\n"
xml += frame("frame", 28, 41, 764, 490)
xml += frame("detail_frame", 28, 537, 380, 171)
xml += frame("companion_frame", 412, 537, 380, 171)
for tag, direction, vert in (("hline", "horizontal", 0), ("vline", "vertical", 1)):
    xml += (f'\t<{tag} x="0" y="0" width="1" height="1" vertical="{vert}">\n'
            f'\t\t<texture>ui_inGame2_pda_line_{direction}</texture>\n\t</{tag}>\n')
for tag, tex in (("patch", "ui_mm_faction_stalker"), ("mark", "ui_xpr_rel_cross"), ("fill", "ui_xpr_rel_fill")):
    xml += f'\t<{tag} x="0" y="0" width="16" height="16" stretch="1">\n\t\t<texture>{tex}</texture>\n\t</{tag}>\n'
xml += txt("txt_l", "l")
xml += txt("txt_c", "c")
xml += txt("txt_r", "r")
xml += txt("txt_big", "l", "letterica18", 20)
xml += txt("txt_wrap", "l", "letterica16", 34, ' complex_mode="1"')
xml += '''\t<btn_mode x="300" y="91" width="180" height="26" stretch="1">
\t\t<texture>ui_button_ordinary</texture>
\t\t<text font="letterica16" align="c" vert_align="c" r="190" g="192" b="190"/>
\t</btn_mode>
\t<auto_check x="752" y="540" width="30" height="30" stretch="1">
\t\t<texture>ui_inGame2_checkbox</texture>
\t\t<text x="-30" font="letterica16" r="170" g="170" b="170">pda_companions_auto</text>
\t</auto_check>
\t<companion_wnd x="420" y="567" width="364" height="136" can_select="0" always_show_scroll="1" stretch="1"/>
</w>
'''
put(os.path.join("ui", "xpr_pda_relations.xml"), xml)

descr = '<w>\n\t<file name="ui\\xpr_relations\\marks">\n'
for i, n in enumerate(("cross", "minus", "plus", "fill")):
    # the fill takes the middle of its cell so filtering cannot pull in a neighbour
    x, y, s = (i * 32 + 8, 8, 16) if n == "fill" else (i * 32, 0, 32)
    descr += f'\t\t<texture id="ui_xpr_rel_{n}" x="{x}" y="{y}" width="{s}" height="{s}"/>\n'
descr += "\t</file>\n</w>\n"
put(os.path.join("ui", "textures_descr", "ui_xpr_pda_relations.xml"), descr)

strings = {
    "eng": {"mode_marks": "View: symbols", "mode_numbers": "View: numbers", "enemy": "Enemy",
            "neutral": "Neutral", "friend": "Friend", "enemies": "Enemies", "neutrals": "Neutrals",
            "friends": "Friends", "rep": "reputation", "rep_with": "Your reputation with them: %s",
            "no_companions": "No companions", "none": "none"},
    "rus": {"mode_marks": "Вид: значки", "mode_numbers": "Вид: числа", "enemy": "Враг",
            "neutral": "Нейтрал", "friend": "Друг", "enemies": "Враги", "neutrals": "Нейтралы",
            "friends": "Друзья", "rep": "репутация", "rep_with": "Ваша репутация у них: %s",
            "no_companions": "Напарников нет", "none": "нет"},
}
for lang, table in strings.items():
    enc = "cp1251" if lang == "rus" else "ascii"
    head = "windows-1251" if lang == "rus" else "us-ascii"
    s = f'<?xml version="1.0" encoding="{head}"?>\n<string_table>\n'
    for k, v in table.items():
        s += f'\t<string id="st_xpr_rel_{k}">\n\t\t<text>{v}</text>\n\t</string>\n'
    s += "</string_table>\n"
    put(os.path.join("text", lang, "st_xpr_pda_relations.xml"), s, enc)
