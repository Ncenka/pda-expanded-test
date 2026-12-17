# Fatal Error Patches and Improvements

Named PDA Mods Compatibility Patches in 1.0.5 and 1.0.6; renamed back in 1.0.7.

## 1.0.9 merged patches

**Don't publish 1.0.9 or later** (nor push `20 Living Devices Patch`) without Erandis's permission: the folder holds
full copies of Erandis's three scripts, which the MIT LICENSE does not cover.

`20 Living Devices Patch` and `21 My Tasks Turn-In` are optional, unticked. They are now the source of these two
patches; decisions and open items stay in `mods\living-devices-patch\CLAUDE.md` and
`mods\my-tasks-turn-in-patch\CLAUDE.md`. `mtti_patch.script` and `expand_fe_task_turn_in.script` both wrap
`pda_map_tasks_row:Fill` and `OnTurnIn`; each calls the previous function, so both apply.
In-game check: tick both; the log has `[MTTI] installed`; a low-tier PDA still shows no remote Turn in.

## 1.0.8 launcher icon options

Both unticked by default, on installer page "Optional fixes". `18 No BIOS Frame` replaces
Fatal Error's `ui_icon_settings.xml` with rects 4 px inside each state (no art shipped).
`19 Transparent Task Board Icon` ships Fatal Error's `taskboard_app.dds` with the black
fill keyed out; rebuild with `tools/build-fe-taskboard-icon.py <source dds>`.
In-game check: patch below Fatal Error; both icons idle and hovered.

## 1.0.7 optional icons

Installer page 1 chooses "Use this mod's PDA icons" (preselected, Expand's choice
2026-12-08) or "Keep my current icons". Keep installs none of folders 01-04, 06-07
and 12-17. Page "Icon style" (badges, size, resolution) shows only for this mod's
icons; every conditional pattern also requires the `PdaIcons` flag `mod`.

In-game check: in the MO2 installer, pick Keep and check that "Icon style" is
skipped and no `expand_fe_pda_hd.dds` or icon ltx is installed; go Back, pick this
mod's icons and check that the page returns and the icons install.

## 1.0.6 PDA receiver tier limit

The tier limits (Almanac, RF app, PDA receiver, remote turn-in) are always installed
from `00 PDA App Access`, whatever the installer choices; minimum tier 2 is fixed (script
constant, no MCM). Expand approved this on 2026-12-08, with the per-frame tier check:
`ui_pda_rf_tuner.pda_receiving` is wrapped, and the check runs only while the receiver is
on and the PDA is charged. The saved on state and frequency are not changed.

In-game check (PDA My Tasks2 enabled): on the h1945, tune the PDA receiver to a known
signal; equip the h1930 or GETAC and check that the signal and indicator stop; equip
the h1945 again and check that they return. Repeat after save/load with the low tier PDA
equipped. The handheld RF receiver must work on any PDA tier. In the MO2 installer,
page 2 shows "Tier limits (always on)" ticked and locked.

## More detail (read only the section the task needs)
- `docs/notes.md` (design details, technical findings): "1.0.4 Non-HD icon resolution option"; "1.0.3 Milspec PDA MCM names"; "1.0.1 remote task turn-in"; "0.1.20 Almanac and RF app access"; "0.1.16 RF receiver app"; "0.1.15 optional PDA My Tasks compatibility"; "0.1.14 optional Advantech zoom fix"; "0.1.13 shared layout configs"; "0.1.12 playable PDA icons only"; "0.1.10 thinner star outlines"; "0.1.9 high-resolution installer previews"; "0.1.8 installer previews"; "0.1.7 optional model names"; "0.1.6 FOMOD"; "0.1.5 textured MilDEF"; "0.1.4 rendered artwork"; "0.1.3 cleaned artwork"; "0.1.2 original artwork"
