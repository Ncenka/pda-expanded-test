# Review: Waypoint and Map Pins 0.1.1

Date 2026-12-16. Profiles for outside users: `Claude Test`, `G.A.M.M.A`. Base: Personal Adjustable Waypoint 2.4.3.
Method: source reading, engine source (baseline), mod-check (0 errors, 96 warnings, mostly inherited lint).
**Nothing was run in game.** Script: [tasks_placeable_waypoints.script](../../src/gamedata/scripts/tasks_placeable_waypoints.script).

## First review's findings (2026-12-16-first-strip.md)

1-4 fixed in 0.1.1. 5 (icon picker `ShowDialog`) is not a bug: the picker is already shown, and the engine ignores
`ShowDialog` on a shown window (`UIDialogWnd.cpp:54`).
Also fixed: deleting a pin released the marker object under the waypoint.
Limit: marker objects already left in a save by the original or 0.1.0 stay there.

## Findings (all inherited from the original): 1-4 fixed in 0.1.2

1. **Renaming a pin does not refresh its label** (verified by reading). `UIPinSettingsWnd:OnAccept` tests `new_name`,
   which is never set, so the label keeps the old text until a load. Fix: test `has_new_text`.
2. **Custom colour on a converted stash mark could crash on load** (inference). `add_mapspot` indexes the map and
   minimap statics without checking them; a vanilla icon without a minimap spot would give nil. All 89 icons of the
   mod have both. Fix: two `if` guards.
3. **Unticking custom colours keeps the old colour** until the next load (verified by reading). Fix: re-add the spot.
4. **Waypoint window Reset shows the old custom name**, not the default, once a name was saved (verified by reading):
   the default is taken from `custom_name`. Fix: build the default without it.

## Minor

- A pin stays on its object id after the object is removed; a reused id would show it on something else (inference).
- Unused MCM strings of removed pages remain; the MCM page is still titled after the original.
- A save made while the pin window is open can leave one unused marker object (verified by reading).

## Consequences of the cut

- A removed waypoint cannot be restored: only the removed toggle hotkey did that.
- Fair Fast Travel travels only to "quick" pins, which only the removed quick-pin hotkey made.

## Order of work

The in-game check.

## In-game checks (not done)

Load a save with pins; set, move, edit, remove the waypoint (also on a pinned point); add, rename, label, recolour,
lock, delete a pin; convert a stash mark; save, load, move and delete after the load; MCM "wipe all"; walk up to the
waypoint; repeat the windows with UI Rework.

## Not covered

`utils_catspaw_common` / `_text` (same as installed copies; common is version 1.18 like 417's), XML layouts.
Users of the dropped `utils_catspaw_hudmarks` / `_mapspots`: nothing breaks with 330 disabled. 329 and 413 ship
their own `_mapspots`; no enabled mod calls `_hudmarks` in `Claude Test`; 452 (`G.A.M.M.A`) ships its own.
