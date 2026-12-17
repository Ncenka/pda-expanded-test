# Meadow Grey PDA Map

Goal: the PDA map of the Meadow (y04_pole) from "Redux X Meadow", redone in the colors of IL BetterMaps Grey, at 4096.

## Decisions

- No settings (**fixed**: one texture; tone, color, sharpening are constants in `tools/build_map.py`).
- Source: the Meadow mod's `map_y04_pole.dds.OLD` (2048, sharpest copy, same layout as the active 1024 file).
  Upscaled with Lanczos, no AI upscaling. The old IL pole map shows the old level: used only as color reference.
- Output BC7, 4096x4096, no mips (needs DX10/11).

## Dependencies and conflicts

- Needs "S.T.A.L.K.E.R. Anomaly Redux X Meadow update 1.6 PBR2" (its level); must load above it and above
  IL_BetterMaps_Grey_1.0. IL is otherwise only the style reference.

## Related installed mods

- S.T.A.L.K.E.R. Anomaly Redux X Meadow update 1.6 PBR2: `textures/map/map_y04_pole.dds` (and `.OLD`).
- IL_BetterMaps_Grey_1.0: `textures/map/map_*.dds`, `textures/ui/ui_global_map.dds`.

## Open items

- Not checked in game yet.
- Publishing needs the Meadow map author's permission (the texture is derived from theirs).
