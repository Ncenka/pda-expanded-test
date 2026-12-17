# Waypoint and Map Pins

Goal: Catspaw's Personal Adjustable Waypoint 2.4.3 cut down to waypoint set/move/edit/remove and map pins
(with the pin edit window), both on the PDA map (Expand, 2026-12-16).

## Decisions

- Removed: HUD markers, hotkeys, cartography mode, ping, autotag/smart pins, mouse-wheel cycling, custom stash icon,
  menu entries clear-nearby and clear-all. Kept: LCtrl / LAlt + right-click.
- **MCM** (`pawsys/pawgen/`): `wp_clear_dist` 5, `uisound` on, `wipe_all` off, `debuglogs` off.
- **Fixed**: context menu entries (`menu_actions.ltx`), icon sets (ltx), pin window layout (script).
- File names, the MCM id and the save keys are the original's: saves and the UI Rework patch keep working.
- The HUD and persistence checkboxes exist but are hidden: UI Rework's patch moves them by name.

## Files

- `tools/strip.py` regenerates `src/gamedata` from the installed original (all but `catsy_paw_mcm.script` and
  `ui_st_paw_lite.xml`), including the bug fixes; version comes from `mod.json`. Change behaviour there while the output is still generated from it.

## Dependencies and conflicts

- Disable `330- Personal Adjustable Waypoint - Catspaw`.

## Related installed mods

- 329- Fair Fast Travel 2.7+: calls `valid_travel_target`, reads `pins`.
- 413- Milspec PDA: reads `current_body_icon` / `body_icon_mode` (now nil, so its default icons apply).
- UI Rework G.A.M.M.A. Style: patches both settings windows and `paw_input_window.xml`.
- fatal-error-1796test: replaces `valid_pda`.
- 287- Massive Text Overhaul: its `catsy_waypoints.xml` can win over ours (same ids).

## Open items

- Not tested in game. Reviews: `docs/reviews/`.
