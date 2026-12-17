# PDA Expanded

Goal: all of Expand's PDA mods in one, with one installer (Expand, 2026-12-16). Continues HD PDA Icons Overhaul 1.0.5
(git history included) since 2.0.0. Not tested in game.

## Decisions (Expand, 2026-12-16)

- Page order: Language, Better Tasklist, Better Taskboard, Expanded PDA Statistic, PDA Relations Redesign, PDA Notes,
  Expanded Notification Sounds, Waypoint and Map Pins, Map Zoom, HD Map, then HD pictures, the Fatal Error pages and Living Devices. Every option has a picture and text.
- All authors gave permission for the merged parts (Expand, 2026-12-16), Catspaw (65) and DeadEnvoy (map ground, 70-73) included.
- Reward: only tasks turned in from the PDA. **MCM** `pda_map_tasks/compensation_percent` (40); **fixed**: one message,
  round up to 50 (`better_tasklist_reward.script`). No money = no message, no rounding. Money paid later by a timer is separate.
- Map zoom: **MCM** `hpio/map_zoom` 6-30 (27).
- HD Map: ground detail of GAMMA's maps (358 DeadEnvoy), AI upscaled, colours and clouds of IL BetterMaps Grey (Expand disliked
  IL's smeared ground). For default GAMMA, or with our Meadow map for Redux X Meadow. Global map in the installer: Sharp
  8192x16384 (default) or Light 4096x8192, both BC1; level maps BC7 (DirectX 10/11).
- A key lowers a raised 3D PDA (Expand, 2026-12-16): **MCM** `hpio/lower_pda_key` (R). Not the aim key (right click is used in the map)
  and not Esc or the PDA key (2.1.2, crash). Expand's setup: R belongs to AmmoCheck One Key, the game's reload is on F10, and
  AmmoCheck's `focuses_pda` didn't lower the PDA.
- MCM: one entry `pdax` (2.1.3). Option paths in this file are written without that prefix. `hpio_mcm` collects the parts' `mcm_page()`,
  keeps the old string ids through `hint` and copies values saved under the old paths once. Living Devices keeps its own page (its own mod).
- Notes: **MCM** `expand_pda_notes/opacity` 30-100 (100), backgrounds only, also a slider in the window. No X: the exes always
  draw it in a title bar, so the window has none.
- The RF receiver exists only with MAC (Fatal Error ships it); it never touches the Radio tab. MAC is not bundled, no page for it.
- Always installed, no option: black and white targets (05, with 20), launcher icon fixes (99 always; 90 and 98 with Fatal Error: Yes).
  Scanlines are on by default.
- Script names and save keys are those of the merged mods: saves stay, and a leftover old mod is
  overridden instead of hooking twice. Only visible names changed.
- 03-06, 09 and the tier limits: **fixed** by the installed option, switches in MCM as before.

## Parts (`src/<folder>/gamedata`)

00 Core (always; `hpio_mcm`: the MCM entry and its General page; `pdax_pda`: lower key and the Relations button), 01-09 pictures, 10 Better Tasklist, 20 Better Taskboard,
30 Expanded PDA Statistic, 35 PDA Relations Redesign, 40 PDA Notes, 50 Expanded Notification Sounds, 60 Map Zoom, 65 Waypoint and Map Pins, 70-73 HD Map, 80-99 Fatal Error,
100 Living Devices patch. Folder numbers are not the page order.

- Installer: `tools/installer/make_fomod.py` writes `src/fomod/*.xml` (edit its table, never the XML) and must run again
  after a version change; `tools/installer/pictures.py` draws the pictures. Pages exist once per language; files install
  through conditions that check language + option, so a hidden page installs nothing.
- 10: `ui_pda_map_tasks.script` is ours now (from PDA My Tasks2). Its `pda.set_active_subdialog` hook is added on
  `actor_on_first_update`: Fatal Error's own hook (on_game_load) doesn't call earlier ones for `eptTasks`.
- Givers (Expand, 2026-12-16): some dialogs call `give_task(id)` without the NPC, so `task_giver_id` is nil (5 of 41 tasks in a log, e.g.
  `lttz_ll_find_doctor`, `devushka_1_give`). `pdax_task_giver.script` wraps `task_manager.CRandomTask.give_task` and remembers the NPC in the open
  dialog (new tasks only, saved in `pdax_task_givers`), for display and the level / faction groups. Never write `task_giver_id` itself: `giver_dead`
  checks and rewards read it. Unknown giver: `ui_pdax_giver_unknown`, a painted render like the 01 pictures, not a flat symbol (Expand, 2026-12-16; `tools/make_unknown_giver.py`). **Fixed**, no MCM.
- Contacts (2.2.0, in 10; Expand, 2026-12-17): `ui_pdax_contacts` (window, replaces `ui_pda_contacts_tab.get_ui`), `pdax_contacts` (people, save key
  `pdax_contacts`), `pdax_dialog` (conversation), `pdax_tasks` (task rules shared with the tasklist). Every remote finish and cancel goes through
  a conversation there, with the game's texts; storyline and blocked tasks, and item tasks with **MCM** `turn_in_item_tasks` off, get an invitation to come.
  The tasklist acts directly only in Warfare or with a PDA model without the tab. No cancel button for tasks that can't be cancelled.
  **Fixed**: 7 days, range of `device_pda` (68 m), list update 5 s while open (its checkbox is kept in `axr_options.ltx`, `pdax_contacts/refresh`).
  Faction lines: edit `tools/contacts/make_lines.py`, never the XML. Mockup: `reports/contacts-mockup` in the workspace. Suite: `pdaxct`.
- Reward hook: `news_manager.relocate_money` is swapped during the task callback, payments stay untouched, because Yellow Stash
  Chance reads them through `dialogs.relocate_money`. It also wraps `xr_effects.pmap_compensate_*`: keep those names.
- 20: the redesign's `pda_16.xml` is left out on purpose: identical to base GAMMA's (293 iTheon) and it would replace Fatal Error's.
- 60: the engine reads `max_zoom` only from game.ltx at start, so the script rewrites our DLTX file
  `mod_game_pdax_map_zoom.ltx`; no runtime change of engine configs.
- 35 (from `pda-relations-redesign`, 2.1.0): replaces `ui_pda_relations_tab.get_ui`, so `pdax_pda`'s caption removal
  only matters without it. Layout and colours **fixed**; no MCM. Marks: `tools/make_relations_marks.py`.
- 65 (from `paw-lite`, 2.1.0): **MCM** `pawsys/pawgen/`; file names, MCM id and save keys are Catspaw's.
  `tools/waypoints_strip.py <original gamedata>` regenerates all but `catsy_paw_mcm.script` and `ui_st_paw_lite.xml`.
  Removed on purpose: HUD markers, hotkeys, cartography, ping, autotag. Related: 329 Fair Fast Travel, 413 Milspec PDA,
  UI Rework (patches its windows), 287 Massive Text Overhaul. Reviews: `docs/reviews/`.
- 80 is installed only with "Fatal Error: Yes": its `mac_mcm.script` is a full copy of Fatal Error 1.7.9.6's launcher
  (its MCM texts are copied in `st_pdax_fe_launcher.xml`).
- Lower key (`pdax_pda.script`): Lua can't unzoom the PDA, so it presses the bound kWPN_RELOAD (or kWPN_FUNC with `g_simple_pda` off)
  through `level.press_action`, from a time event and after a log `flush`. 2.1.2 did it inside `on_before_key_press`; crash cause not proven
  (no log, no dump). Expand (2026-12-16): F10 only reloads, F11 hides the HUD. With 2.1.5, R puts the PDA away instead of lowering it, although the log
  says `PDA lowered=true` right after our key press. Cause open, no script found in the profile; 2.1.6 logs 2 s of PDA state and keys after the press (remove once solved).
- HD maps: `tools/hdmap/build_maps.py` (work files in `reports/hdmap`). No ageing of roads (Expand, 2026-12-16: the
  abandoned look of 2.0.2-2.1.3 is dropped; `weather.py` is in git before 2.1.4). Uses the small video model on purpose:
  realesrgan-x4plus smears the ground. Notes icon: `tools/make_notes_icon.py`.
- Tests: `tests/unit` (reward, map zoom, lower key, MCM tree, task givers, contacts and their conversations).

### Pictures (01-09)

- 09 Scanline style: KVMA-like scanlines and saturation .65 baked into copies of the 01 and 02 sheets (`tools/scanlines.py`,
  run again after either sheet changes). The sniper picture's reticle is the 06 overlay texture at 60 % (Expand, 2026-12-15).
- **MCM** `hpio/` (Expand, 2026-12-14: every option except the HD pictures): switches `quest_pictures`,
  `offline_portraits`, `frames`, `notify_frames`, `pda_frames`, `crosshair` (all on), `portrait_scale` 1-3 (2),
  `brightness` 60-220 (140), `crosshair_opacity` 20-100 (60). `00 Core` (`hpio_mcm`, strings) is always installed;
  the page lists only installed parts; without the core the parts stay off.
- Painted HD pictures only; the Clean style was dropped (Expand, 2026-12-16), its code removed from `tools/`.
- **Fixed**: frame corner colours (`taskboard_icon_frames.script`).
- 04 also frames the Contacts portraits (NPC frame) and Encyclopedia pictures (double line; achievement articles: notches at two
  opposite corners) after Expand's choice B/C (2026-12-16); MCM `pda_frames` (on). Pieces by `tools/make_pda_frames.py`. The statistics tab of our `soc-style-pda` (leaderboard: NPC frame, achievements: notched ring) is framed too
  (2026-12-16, wraps `socpda_stats_tab:InitControls/OnOpen`; not tested in game). The engine's own Statistics tab is built from XML: not framed. Message history: `modxml_zzz_hpio_log_frames.script`
  adds the notification frame as `auto_static` children of the picture node (DXML; MCM `pda_frames`, applies after a load).
- 04 also frames the task cards of PDA My Tasks (`ui_pda_map_tasks`, wraps `pda_map_tasks_row:Fill`; MCM `frames`), and 03's idea applies there: a squad giver gets its first member's portrait (`offline_portraits`). Not tested in game (2026-12-16).
- Script and texture names are the old mods', so a leftover old mod overrides files instead of hooking twice.
- 04 and 05 are independent scripts on the same cards: each acts once per picture; 05 keeps the cut texture rect.

- Storyline compass (`ui_iconsTotal_storyline`): drawn by `tools/story_compass.py`; `tools/put_picture.py` puts one picture into a finished 01 / 02 sheet, then run `scanlines.py`.
  `pack.py` doesn't know the compass ids: put it in again after a full rebuild.

Generators: `tools/` (01, 09), `tools/quest-items/` (02), `tools/frames/` (04), `tools/scope.py` (06), `tools/npc-map/` (08).

## Dependencies and conflicts

- 03, 05, 06 need 20. 08 needs `29- Dux's Innemurable Characters Kit`. 80-99 need Fatal Error 1.7.9.6.
- Replaces the mods listed in the readmes. Load below the taskboard mods, Fatal Error, Living Devices and Redux X Meadow.
- Profile `Claude Test` (2026-12-16): no file of ours replaces a winning file of another mod, apart from the merged ones
  (textures not checked).

## Related installed mods

- Yellow Stash Chance (ours): wraps `task_manager.task_callback`, `dialogs.relocate_money`.
- fatal-error-1796test: `mac_mcm.script`, `pda_16.xml`, its `pda.set_active_subdialog` hook.
- 293 iTheon, 478 lizzardman, 463 Tasks QoL Pack: base GAMMA taskboard files replaced or patched by 20.
- UI Rework G.A.M.M.A. Style: message layout that 07 scales. Living Devices v1.6: replaced by 100.

## Open items

- 2.2.0 (Contacts): all 9 scenarios of suite `pdaxct` passed on 2026-12-17 (`docs/history.md`). Open: checks by hand. 2.2.1 (restock time for service people only, stronger row highlight; Expand, 2026-12-17) is not tested in game.
- 2.1.6 (compass, chimera, key log) and 2.1.5 (remembered givers, unknown-giver picture) is not tested in game.
- Nothing of 2.0.0 to 2.1.0 is tested in game, the MO2 installer included. The lower key was checked in the engine source only.
- The "(Claude live)" MO2 mods of `paw-lite` and `pda-relations-redesign` override 35 and 65 if left enabled.
- The old repositories stay until 2.0.0 is tested; then move their `docs/` and generators (notes strings, FE
  icons) here and archive them in `D:\Claude Mods\_retired-mods`. Until then part details: the `CLAUDE.md` of `soc-style-pda`, `pda-notes`,
  `pda-notification-sounds`, `taskboard-redesign-fixes`, `meadow-grey-pda-map`, `fatal-error-patches-and-improvements`.
- GitHub: `expand0501/pda-expanded`, public (Expand, 2026-12-16); 2.1.6 is a prerelease.
- The installer pictures are drawn, except statistics and task cards (game screenshots).

## More detail

- `docs/notes.md`: art decisions of the 01 pictures. `docs/npc-portraits.md`, `docs/quest-pictures.md`.
- `docs/history.md`: changelog of HD PDA Notification Icons.
