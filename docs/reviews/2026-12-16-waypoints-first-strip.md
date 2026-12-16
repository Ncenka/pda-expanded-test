# Review: Waypoint and Map Pins 0.1.0

Date 2026-12-16. Profiles checked for outside users of the mod's API: `Claude Test`, `G.A.M.M.A`. Base: Personal
Adjustable Waypoint 2.4.3. Method: source reading, luacheck / mod-check (0 errors), reference search. **Nothing was run
in game.** Script: [tasks_placeable_waypoints.script](../../src/gamedata/scripts/tasks_placeable_waypoints.script).

## Found and fixed while stripping (0.1.0)

- A removed block also took `local using_modded_exes`: pin colours and labels would have silently stopped working.
- UI Rework moves `check_hud`, `check_pers`, `check_wphud` by name: removing them would crash both windows. Hidden instead.
- The chosen icon set and icon were stored only in the removed MCM pin page: now restored from the save
  (only the current set's icon; other sets start from their default).

## Findings, open

1. **Pin lost after removing a waypoint on the same empty-map point** (verified by reading, inherited).
   Set a waypoint on empty ground, add a pin there, remove the waypoint: `cancel_task` marks the marker object unused
   even though a pin holds it, and the next cleanup releases it. Fix: skip that in `cancel_task` when `pins[id]` exists.
2. **Marker objects pile up** (verified by reading, inherited; no longer covered by the removed hotkey path).
   `func_wp_mov` never releases the empty-map point the waypoint leaves, and `script_zones` is not saved, so after a
   load, deleting a pin does not release its object. Each leaves an invisible `script_zone` in the save.
   Fix: release the old point on move when no pin uses it; rebuild `script_zones` from pins and waypoint on load.
3. **Crash on OK / Apply if the pinned NPC dies while its window is open** (inference, inherited, rare):
   `npc_on_death_callback` deletes the pin, then `OnAccept` / `ApplyIconToPin` index `pins[id]`. Fix: close if nil.
4. **One `actor_on_net_destroy` registration per opened pin window is never removed** (verified by reading,
   inherited): `UIPAWIndicator:InitCallBacks`. Fix: unregister in `Destroy`.
5. **Icon picker arrow button calls `ShowDialog` on the picker** (unknown, inherited): check in game that no input
   stays captured after closing the pin window with the picker open.

## Consequences of the cut (not bugs)

- A removed waypoint cannot be brought back (that was the toggle hotkey); "Waypoint active" unticked just removes it.
- Fair Fast Travel: travel to pins only works for quick pins made earlier; new pins cannot be quick pins.
- Milspec PDA body icons "set" / "faction" modes of the original no longer apply.
- Old temporary autotag pins are deleted once on load.
- Saved MCM choices for menu entry visibility and default pin icons are ignored.

## Order of work

1, 2, 3, 4 (each a few lines), then the in-game check below.

## In-game checks (not done)

Load an existing save with pins; set, move, edit, remove the waypoint; add, recolour, rename, label, lock, delete a
pin; picker open then Cancel / OK / Esc; LCtrl and LAlt right-click; convert a stash mark; save, load, level change;
MCM page and "wipe all". Repeat the window checks with UI Rework enabled.

## Not covered

`utils_catspaw_common` / `_text` (copied unchanged, only spot-read), XML layouts, map spot definitions.
