"""Copies a built HD map package into src/70..79, each file once: python tools/hdmap/import_maps.py <package>

<package> holds "<Light|Sharp> - <Default|Redux> - <Clear|Clouds>/gamedata/textures" (HD-Map 0.2.4). Light is the
resolution of the game's maps, Sharp the upscaled one, Default / Redux the Meadow level (GAMMA / Redux X Meadow).
A file goes into the folder of exactly the choices it depends on."""
import filecmp, itertools, os, shutil, sys

SRC = os.path.abspath(os.path.dirname(os.path.abspath(__file__)) + '/../../src')
RES, MEADOW, SKY = ('Light', 'Sharp'), ('Default', 'Redux'), ('Clouds', 'Clear')
FOLDERS = {('Light', None, None): '70 HD Map Light', ('Sharp', None, None): '71 HD Map Sharp',
           ('Light', None, 'Clouds'): '72 HD Map Light Clouds', ('Light', None, 'Clear'): '73 HD Map Light Clear',
           ('Sharp', None, 'Clouds'): '74 HD Map Sharp Clouds', ('Sharp', None, 'Clear'): '75 HD Map Sharp Clear',
           ('Light', 'Default', None): '76 HD Map Light Meadow', ('Light', 'Redux', None): '77 HD Map Light Meadow Redux X',
           ('Sharp', 'Default', None): '78 HD Map Sharp Meadow', ('Sharp', 'Redux', None): '79 HD Map Sharp Meadow Redux X'}

package = sys.argv[1]
def path(res, meadow, sky, name=''):
    return os.path.join(package, '%s - %s - %s' % (res, meadow, sky), 'gamedata', 'textures', name)

def names(variant):
    top = path(*variant)
    return sorted(os.path.relpath(os.path.join(d, f), top) for d, _, files in os.walk(top) for f in files)

variants = list(itertools.product(RES, MEADOW, SKY))
files = names(variants[0])
assert files and all(names(v) == files for v in variants), 'the variants hold different files'
for folder in FOLDERS.values():
    shutil.rmtree(os.path.join(SRC, folder), ignore_errors=True)
for res, name in itertools.product(RES, files):
    same = lambda a, b: filecmp.cmp(path(res, *a, name), path(res, *b, name), shallow=False)
    by_meadow = not all(same(('Default', s), ('Redux', s)) for s in SKY)
    by_sky = not all(same((m, 'Clouds'), (m, 'Clear')) for m in MEADOW)
    assert not (by_meadow and by_sky), name + ' depends on both the Meadow and the clouds'
    for meadow in (MEADOW if by_meadow else (None,)):
        for sky in (SKY if by_sky else (None,)):
            out = os.path.join(SRC, FOLDERS[res, meadow, sky], 'gamedata', 'textures', name)
            os.makedirs(os.path.dirname(out), exist_ok=True)
            shutil.copy2(path(res, meadow or 'Default', sky or 'Clouds', name), out)
for folder in FOLDERS.values():
    found = [os.path.join(d, f) for d, _, fs in os.walk(os.path.join(SRC, folder)) for f in fs]
    print(folder, len(found), 'files', sum(map(os.path.getsize, found)) >> 20, 'MB')
