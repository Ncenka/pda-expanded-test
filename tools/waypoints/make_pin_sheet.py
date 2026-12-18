"""Builds textures/ui/paw/ui_icons_paw.dds of 65 Waypoint and Map Pins: only the ten pin icons the pin window offers.

Usage: python tools/waypoints/make_pin_sheet.py <ui_icons_paw.dds of Catspaw's PAW 2.4.3 (1024x1024)> [out.dds]
Without `out` the file in src is replaced. The big sheet is in the git history of this repo (before 2.7.0).
The positions here are the ones of ui_catsy_paw_texd.xml: change both together.
"""
import struct
import sys
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "src" / "65 Waypoint and Map Pins" / "gamedata" / "textures" / "ui" / "paw" / "ui_icons_paw.dds"

# id: (x, y, w, h) on the old sheet -> (x, y) on the new one
SPRITES = {
    "ui_icons_paw_pin_redround32":     ((32, 0, 32, 32),    (32, 0)),
    "ui_icons_paw_pin_redmodern32":    ((64, 0, 32, 32),    (64, 0)),
    "ui_icons_paw_pin_redpush32":      ((96, 0, 32, 32),    (96, 0)),
    "ui_icons_paw_pin_yelpush32":      ((128, 0, 32, 32),   (128, 0)),
    "ui_icons_paw_pin_whtsimple32":    ((160, 0, 32, 32),   (160, 0)),
    "ui_icons_paw_pin_stalker64":      ((0, 32, 64, 64),    (0, 32)),
    "ui_icons_paw_btn_icon":           ((192, 160, 64, 64), (64, 32)),
    "ui_icons_paw_pin_cursor_flag_f":  ((768, 96, 64, 64),  (128, 32)),
    "ui_icons_paw_pin_cursor_flag_n":  ((832, 96, 64, 64),  (192, 32)),
    "ui_icons_paw_pin_cursor_flag_e":  ((896, 96, 64, 64),  (0, 96)),
}
SIZE = 256


def read_dds(path):
    d = Path(path).read_bytes()
    assert d[:4] == b"DDS ", "not a DDS"
    h, w = struct.unpack("<II", d[12:20])
    assert (w, h) == (1024, 1024) and len(d) == 128 + w * h * 4, "expected the 1024x1024 A8R8G8B8 sheet"
    return Image.frombuffer("RGBA", (w, h), d[128:], "raw", "BGRA", 0, 1)


def write_dds(img, path):
    w, h = img.size
    header = b"DDS " + struct.pack("<7I", 124, 0x100F, h, w, w * 4, 0, 1) + bytes(44)
    header += struct.pack("<8I", 32, 65, 0, 32, 0xFF0000, 0xFF00, 0xFF, 0xFF000000)
    header += struct.pack("<5I", 0x1000, 0, 0, 0, 0)
    assert len(header) == 128
    Path(path).write_bytes(header + img.tobytes("raw", "BGRA"))


def main():
    src = read_dds(sys.argv[1])
    out = Image.new("RGBA", (SIZE, SIZE), (0, 0, 0, 0))
    for box, to in SPRITES.values():
        x, y, w, h = box
        out.paste(src.crop((x, y, x + w, y + h)), to)
    write_dds(out, sys.argv[2] if len(sys.argv) > 2 else OUT)


main()
