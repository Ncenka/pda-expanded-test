# zoneOS edition of PDA Expanded (plan, 2026-12-18)

Expand (2026-12-18): zoneOS (estebanaraya, https://github.com/estebanaraya/zoneos, MIT) will become the base for many
players; PDA Expanded gets a second edition for it. Nothing decided beyond that; nothing coded.

What we know (its site and repo only, 0.5.2-alpha of 2026-12-17; the public repo has **no gamedata**, so which files it
overrides is unknown until the release zip is read):
- Replaces PDA, HUD, inventory, loot, trade, crafting. Pages: Home, Map, Tasks, Messages, Relations, Guide, Statistics,
  Radio, a Settings hub (no API to add pages to it: add-ons keep their own MCM page).
- Needs modded exes 2026.10.11+ (our baseline 2026.11.27 is newer: fine), Wearable Devices 0.10.3+, DX11 only, loads last.
- Add-on API (19 documented functions, "internal functions not stable"): gate with `utils_pdar_guard.enabled()` and
  `utils_pdar_guard.VERSION`; `ui_pdar_shell.register_tab(id, ctor, rail)` (the rail fits **three** extra tabs);
  `utils_pdar_kit` (drawing), `utils_pdar_color` / `utils_pdar_theme` (tokens `surface.panel`, `ink.1`, ...),
  `utils_pdar_messages.on_news`, `utils_pdar_map.create` (embedded map panes only). Native points that stay: dynamic
  tabs, map spot menu callbacks, DXML map spots, map texture packs, encyclopedia hooks; wrappers of
  `pda.set_active_subdialog` must call the previous one. No keyboard input in 3D PDA tabs. Lua VM is fresh per load.
- Not documented in zoneOS (so: gaps we can fill, until proven otherwise): task-giver contacts and remote turn-in or
  cancel, remembered givers, reward for PDA turn-in, the taskboard, notes, notification sounds, item icons in
  notifications, HD quest / NPC pictures, map pins and waypoints, map zoom limit, HD map textures, Russian text,
  Fatal Error / Living Devices pages. Tasks / Messages / Relations / Statistics pages are not described in detail.

Parts in the zoneOS edition (proposal; "unknown" = decide after reading the zip):

| Part | zoneOS edition |
|---|---|
| 12 Task Rules, giver memory, reward | keep as is (no UI) |
| 11 Contacts | port: zoneOS tab 1 (`register_tab`, drawn with the kit and theme tokens) |
| 20 Taskboard | port: zoneOS tab 2, or keep as a native dynamic tab (unknown: how it looks there) |
| 40 Notes | port: zoneOS tab 3; typing in a 2D window of its own (no keys in 3D tabs) |
| 10 Tasklist UI, 30 Statistics, 35 Relations | leave out: zoneOS redraws these pages |
| 00 header panels, Relations button, 04 PDA frames, 07 | leave out |
| 00 lower key, 50 sounds, `pdax_news_items` | keep; news picture drawing: unknown (zoneOS draws the HUD) |
| 01-03, 05, 06, 08, 09 pictures | keep where zoneOS shows the game's icons (unknown which) |
| 60 Map zoom, 65 Pins, 70-79 HD Map | keep (native spots and textures); check its Grey / Posterised looks on our maps |
| 80-99 Fatal Error, 100 Living Devices | unknown |

Build: one source tree, one installer with a first page "PDA: GAMMA / zoneOS" (**fixed** by the installed option,
like 03-06), plus a runtime check in every UI part (`pdax_zoneos.active()`) so the GAMMA edition never draws over
zoneOS. Two zips only if Expand prefers them (same source, `build.ps1` run twice).

Order: (1) read the 0.5.2 zip, conflict table; (2) runtime check only, a release that is safe on zoneOS;
(3) installer page; (4) Contacts tab; (5) Taskboard, Notes; (6) `pdaxct` on a zoneOS profile (Expand makes it).
Risks: alpha API may change (check `VERSION`); three-tab rail shared with other add-ons; its English-only UI next to our Russian.
