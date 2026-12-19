"""Copies a built HD map package into src/70 and src/71: python tools/hdmap/import_maps.py <package>

<package> holds "Sharp - <Default|Redux> - Clouds/gamedata/textures" (HD-Map 0.2.4 and later). Only the
upscaled ("Sharp") maps with clouds ship: "Sharp - Default - Clouds" goes whole into 70 HD Map (Meadow of GAMMA included);
the files of "Sharp - Redux - Clouds" that differ from it (the Meadow of Redux X Meadow) go into 71 HD Map Redux X Meadow,
which the installer lays over 70."""
import filecmp, os, shutil, sys

SRC = os.path.abspath(os.path.dirname(os.path.abspath(__file__)) + '/../../src')
package = sys.argv[1]
def top(meadow):
    return os.path.join(package, 'Sharp - %s - Clouds' % meadow, 'gamedata', 'textures')

def names(root):
    return sorted(os.path.relpath(os.path.join(d, f), root) for d, _, files in os.walk(root) for f in files)

default, redux = top('Default'), top('Redux')
files = names(default)
assert files and names(redux) == files, 'the variants hold different files'
for folder in ('70 HD Map', '71 HD Map Redux X Meadow'):
    shutil.rmtree(os.path.join(SRC, folder), ignore_errors=True)
for name in files:
    changed = not filecmp.cmp(os.path.join(default, name), os.path.join(redux, name), shallow=False)
    for folder, root in (('70 HD Map', default), ('71 HD Map Redux X Meadow', redux)):
        if folder.startswith('70') or changed:
            out = os.path.join(SRC, folder, 'gamedata', 'textures', name)
            os.makedirs(os.path.dirname(out), exist_ok=True)
            shutil.copy2(os.path.join(root, name), out)
for folder in ('70 HD Map', '71 HD Map Redux X Meadow'):
    found = [os.path.join(d, f) for d, _, fs in os.walk(os.path.join(SRC, folder)) for f in fs]
    print(folder, len(found), 'files', sum(map(os.path.getsize, found)) >> 20, 'MB')
