# PDA Expanded

Goal: all of Expand's PDA mods in one, with one installer (Expand, 2026-12-16). Continues HD PDA Icons Overhaul 1.0.5
(git history included) since 2.0.0. Not tested in game.

## Decisions (Expand, 2026-12-16)

- Page order: Language, Better Tasklist, Better Taskboard, Expanded PDA Statistic, PDA Relations Redesign, PDA Notes,
  Expanded Notification Sounds, Waypoint and Map Pins, Map Zoom, HD Map, then HD pictures, the Fatal Error pages and Living Devices. Every option has a picture and text.
- All authors gave permission for the merged parts (Expand, 2026-12-16), Catspaw (65) and DeadEnvoy (map ground, 70-79) included.
- Reward: only tasks turned in from the PDA. **MCM** `pda_map_tasks/compensation_percent` (40); **fixed**: one message,
  round up to 50 (`better_tasklist_reward.script`). No money = no message, no rounding. Money paid later by a timer is separate.
- Map zoom: **MCM** `hpio/map_zoom` 6-30 (27).
- HD Map (Expand, 2026-12-17): the maps of package HD-Map 0.2.4 (made outside this repo), copied by
  `tools/hdmap/import_maps.py <package>`; never edit 70-79 by hand. Installer: none, default or upscaled resolution, Meadow of
  GAMMA or Redux X Meadow, clouds or not. No "whole-Zone map of the Meadow mod" option: the mod ships none (Expand: skip).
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

00 Core (always; `hpio_mcm`: the MCM entry and its General page; `pdax_pda`: lower key and the Relations button), 01-09 pictures, 10 Better Tasklist, 11 Better Contacts, 12 Task Rules (shared by 10 and 11, installed with either), 20 Better Taskboard,
30 Expanded PDA Statistic, 35 PDA Relations Redesign, 40 PDA Notes, 50 Expanded Notification Sounds, 60 Map Zoom, 65 Waypoint and Map Pins, 70-79 HD Map, 80-99 Fatal Error,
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
- 10 and 11 are separate installer options, both on, each works alone (Expand, 2026-12-17; 2.4.0). 12 holds `pdax_tasks` (rules, map spots, `show_on_map`,
  time texts), `pdax_task_giver`, the reward message and the Better Tasklist MCM page (also the rules for Contacts); 11 has its own page. 10 checks for `pdax_contacts.script` (without it its buttons act at once);
  `pdax_tasks.show_on_map` uses the tasklist's sub tab when `ui_pda_map_tasks.script` exists, else switches to the game's map tab.
- Contacts (2.2.0, 11 since 2.4.0; Expand, 2026-12-17): `ui_pdax_contacts` (window, replaces `ui_pda_contacts_tab.get_ui`), `pdax_contacts` (people, save key
  `pdax_contacts`), `pdax_dialog` (conversation), `pdax_tasks` (task rules shared with the tasklist). Every remote finish and cancel goes through
  a conversation there, with the game's texts; storyline and blocked tasks, and item tasks with **MCM** `turn_in_item_tasks` off, get an invitation to come; the NPC answers "where" (then "Check location" opens the map) and "coming" (2.5.4).
  The tasklist acts directly only in Warfare or with a PDA model without the tab. No cancel button for tasks that can't be cancelled.
  **MCM** `pdax_contacts/nearby_radius` 20-300 m (68; Expand, 2026-12-17). **Fixed**: 7 days, list update 5 s while open (its checkbox is kept in `axr_options.ltx`, `pdax_contacts/refresh`).
  All phrases: edit `tools/contacts/phrases.txt`, then run `make_lines.py`, never the XML (Expand rewrites them himself; a later version). Mockup: `reports/contacts-mockup` in the workspace. Suite: `pdaxct`.
- Reward hook: `news_manager.relocate_money` is swapped during the task callback, payments stay untouched, because Yellow Stash
  Chance reads them through `dialogs.relocate_money`. It also wraps `xr_effects.pmap_compensate_*`: keep those names.
- 20: no "Cancel tasks" section (Expand, 2026-12-17; 2.5.4): its window code is gone, also when 10 and 11 are not installed. The backend (`pda_taskboard_cancel`, `tcd_cancel_details`, their strings) is still shipped, unused by our windows.
- 20: the redesign's `pda_16.xml` is left out on purpose: identical to base GAMMA's (293 iTheon) and it would replace Fatal Error's.
- 60: the engine reads `max_zoom` only from game.ltx at start, so the script rewrites our DLTX file
  `mod_game_pdax_map_zoom.ltx`; no runtime change of engine configs.
- 35 (from `pda-relations-redesign`, 2.1.0): replaces `ui_pda_relations_tab.get_ui`, so `pdax_pda`'s caption removal
  only matters without it. Layout and colours **fixed**; no MCM. Marks: `tools/make_relations_marks.py`.
- 65 (from `paw-lite`, 2.1.0): **MCM** `pawsys/pawgen/`, Catspaw's names; details: `docs/notes.md`, "Waypoint and Map Pins".
- 80 is installed only with "Fatal Error: Yes": its `mac_mcm.script` is a full copy of Fatal Error 1.7.9.6's launcher
  (its MCM texts are copied in `st_pdax_fe_launcher.xml`).
- Lower key (`pdax_pda.script`, presses the bound reload action; keys other mods send during that press are dropped since 2.5.0, **MCM** `hpio/lower_pda_key_alone` (on; Expand, 2026-12-17, 2.5.7)): `docs/notes.md`, "Lower key".
  The Escape came from MCM Keybind Overview v0.9.18 (shortcut F10 = Expand's reload key; its MCM `open_to` presses Escape), log of 2026-12-17.
  The diagnostics are gone since 2.5.6; one log line per dropped key stays.
- Contacts map marker: spot type `pdax_contact_location` of our own (2.5.6, `modxml_pdax_contacts_spot`, VIP picture), never the game's VIP type.
- Better Tasklist hides the cancel list of the standalone "Custom iTheon's PDA Taskboard Gamma" (not in GAMMA) only without our part 20.
- No panel behind the tab buttons (Expand, 2026-12-17; 2.5.0): `modxml_pdax_header` (00) moves the game's panels away, our own XMLs have none above y 87. **Fixed**.
- Map top (2.5.4): the same script starts the map at y 156 in place of 149 and shortens it, bottom unchanged. **Fixed**. The vertical scroll bar's length is the engine's (`scroll_bar.xml`), so it ends 7 units lower.
- Language change while playing (2.5.4): our cached windows are dropped on `on_localization_change` and built again. The game's own Encyclopedia caches its window too and keeps the old texts until a save is loaded; not ours.
- Active Task UI Enhancements: `ui_pda_map_tasks` moves its counter to 43, 101 while it is at that mod's default place (its MCM values). **Fixed**.
- Text fit (20): options are `pda_taskboard/text_fit_*`; `moved_from` in `taskboard_text_fit_mcm` brings old values over.
- Notes icon: `tools/make_notes_icon.py`.
- Item notifications (00, `pdax_news_items`, 2.4.0, Expand 2026-12-17): wraps `news_manager.relocate_item` ("in" and, since 2.5.5, "out"; not while talking) and draws the
  item's inventory icon over the dimmed game picture in `on_news_received` (the engine shows a news without delay synchronously). **Fixed**, no MCM.
- 3t buttons: a Lua `SetWndSize` doesn't resize their background (engine), so buttons get XML nodes of their own size (`btn_<w>x<h>` in 11).
- Tests: `tests/unit` (reward, map zoom, lower key, MCM tree, task givers, contacts and their conversations, header panels with the real DXML parser).

### Pictures (01-09)

- 09 Scanline style: KVMA-like scanlines and saturation .65 baked into copies of the 01 and 02 sheets (`tools/scanlines.py`,
  run again after either sheet changes).
- Sniper picture `ui_inGame2_Odin_vistrel` (Expand, 2026-12-17; 2.4.0): black and white, no reticle in the picture; 06 draws it (MCM `crosshair`,
  `crosshair_opacity`) on taskboard cards, the tasklist and notifications. Notifications fade children by replacing their alpha, so they use
  `qip_scope_<20..90>.dds` with the opacity baked in (`tools/scope.py`); found by its texture rect in the 01/09 sheet. Not in the message history (XML).
- **MCM** `hpio/` (Expand, 2026-12-14: every option except the HD pictures): switches `quest_pictures`,
  `offline_portraits`, `frames`, `notify_frames`, `pda_frames`, `crosshair` (all on), `notify_frame_style` "bevel" / "plain" (bevel; Expand, 2026-12-17, 2.5.4), `portrait_scale` 0.5-3 (2),
  `brightness` 60-220 (140), `crosshair_opacity` 20-100 (60). `00 Core` (`hpio_mcm`, strings) is always installed;
  the page lists only installed parts; without the core the parts stay off.
- Painted HD pictures only; the Clean style was dropped (Expand, 2026-12-16), its code removed from `tools/`.
- **Fixed**: frame corner colours (`taskboard_icon_frames.script`). Notifications: the bevel (default) shows a dark triangle over the game picture, accepted (Expand, 2026-12-17). Contacts portraits: plain frame, no cut corner.
- Notification pictures: the engine crops them to the box in UI units (16:9: 25% of the width); `pdax_news_items` (00) shows wide ones whole. **Fixed**. The pictures
  themselves are fine, don't redraw them for that (scales; Expand, 2026-12-17). The message history has the same engine crop, not changed.
- 04 also frames Contacts portraits, Encyclopedia pictures, our statistics tab and the message history (MCM `pda_frames`); details: `docs/notes.md`, "PDA frames".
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
- active-task-ui-enhancements-v0.3.0: `atue_counter.set_pos`, `atue_journal.DEFAULTS`.
- fatal-error-1796test: `mac_mcm.script`, `pda_16.xml`, its `pda.set_active_subdialog` hook.
- 293 iTheon, 478 lizzardman, 463 Tasks QoL Pack: base GAMMA taskboard files replaced or patched by 20.
- UI Rework G.A.M.M.A. Style: message layout that 07 scales. Living Devices v1.6: replaced by 100.

## Open items

- 2.5.9 (2.5.8 hook): not tested in game. Corpse quests (`tasks_recover_item_on_corpse`) take the picture of the spawned item (`zzz_quest_item_pictures`, `corpse_item`), but their 4 items `rioc_sid_item_1/2` (Sidorovich's case and safe container), `rioc_duty_item`, `rioc_ecolog_item` have no picture yet (needs art). Fetch items still without a picture: `guitar_a`, `harmonica_a` (the game's world models render with wrong texture mapping in Blender: streaks, black; removed in 2.5.10), `hand_watch` (the game's model is a battery) and `device_torch_nv_1/2` (no usable model). Other task types may lack pictures (multifetch, delivery, fate, stash, scanner): audit not done.
- 2.5.7: not tested in game. Check: taskboard cards match their tasks (picture, title, text), MCM `lower_pda_key_alone` on and off. Also check: delivery card labels in both languages, receiver +1 from Off. Review 2026-12-17 (`docs/reviews/2026-12-17-2.5.6.md`): findings 4 and 7 open.
- 2.5.4: all 15 `pdaxct` scenarios passed (2026-12-17), the new Contacts answers included. Not tested in game: map gap, language switch, Back to Launcher, plain frame, taskboard without the cancel section; looks by eye.
- 2.5.6: not tested in game. Check: Contacts "Show on map" marker, lower key still works.
- 2.5.0 to 2.5.3: lower key works in Expand's game (2026-12-17). Not tested: tabs without the panel, counter place, MCM values after the move.
- 2.4.0: all 15 `pdaxct` scenarios passed (2026-12-17, over two runs). Looks (icons, reticle, buttons) not checked by eye. The MO2 live link `PDA Expanded - 10 Better Tasklist (Claude live)`
  no longer holds Contacts and the task rules: it needs links for 11 and 12 too.
- 2.2.0 (Contacts): all 9 scenarios of suite `pdaxct` passed on 2026-12-17 (`docs/history.md`). Open: checks by hand. 2.2.1 (restock time for service people only, stronger row highlight; Expand, 2026-12-17) is not tested in game.
- 2.1.6 (compass, chimera, key log) and 2.1.5 (remembered givers, unknown-giver picture) is not tested in game.
- Nothing of 2.0.0 to 2.1.0 is tested in game, the MO2 installer included. The lower key was checked in the engine source only.
- Merged mods' folders archived in `D:\Claude Mods\_retired-mods` (Expand, 2026-12-17, with git). Their MO2 live mods
  `PDA Notification Sounds` and `SoC style PDA statistic window (Claude live)` point at nothing: Expand removes them. GitHub repos unchanged.
- GitHub: `expand0501/pda-expanded`, public (Expand, 2026-12-16); 2.1.6 is a prerelease.
- The installer pictures are drawn, except statistics and task cards (game screenshots).

## More detail

- `docs/notes.md`: art decisions of the 01 pictures. `docs/npc-portraits.md`, `docs/quest-pictures.md`.
- `docs/history.md`: changelog of HD PDA Notification Icons.
- `docs/parts/<old folder>/`: the merged mods' last `CLAUDE.md` (`overview.md`), changelog, notes, test plans.
- Their generators (paths changed, not run since): `tools/notes/`, `tools/relations/`, `tools/waypoints/`, `tools/hdmap/`
  (HD-Map package: `build_hd_sets.py`), `tools/fatal-error/` (writes to `reports/` in the old layout; copy into 80-99 by hand).
