# PDA Expanded

Goal: all of Expand's PDA mods in one, with one installer (Expand, 2026-12-16). Continues HD PDA Icons Overhaul 1.0.5
(git history included) since 2.0.0. Not tested in game.

## Decisions (Expand, 2026-12-16)

- Page order: Language, Better Tasklist, Better Taskboard, Expanded PDA Statistic, PDA Relations Redesign, PDA Notes,
  Expanded Notification Sounds, Simplified Personal Adjustable Waypoints (part 65; credit CatsPaw), Map Zoom, HD Map, Redux × Meadow HD Map, then HD pictures, the Fatal Error pages and Living Devices. Every option has text and one picture (65 has none). Always installed, no option: 03 Offline portraits fix and 07 Larger message portraits (MCM sets them). Credits in the FOMOD text, README and MCM: ONLYTILT (Better Tasklist), 1xaxa (Better Taskboard), qqq (Statistic co-author), Invertlook (HD Map), CatsPaw (65).
- All authors gave permission for the merged parts (Expand, 2026-12-16), Catspaw (65) and DeadEnvoy (map ground, 70-71) included.
- Reward: only tasks turned in from the PDA. **MCM** `pda_map_tasks/compensation_percent` (40); **fixed**: one message,
  round up to 50 (`better_tasklist_reward.script`). No money = no message, no rounding. Money paid later by a timer is separate.
- Map zoom: **MCM** `hpio/map_zoom` 6-30 (27).
- HD Map (Expand, 2026-12-19): only the sharp maps with clouds ship (`70 HD Map`; package HD-Map 0.3.1, copied by
  `tools/hdmap/import_maps.py <package>`, never edit by hand). Page "HD Map": checkbox "HD Map"; off = we don't touch the maps.
  Next page "Redux × Meadow HD Map" (only with HD Map on): adds `71 HD Map Redux X Meadow` over 70; NotUsable unless the mod "Redux X Meadow" (not base GAMMA, not
  the stock Meadow map) is active in MO2 (file dependency `zzzzz_for_level_add_redux.script`). Dropped: other resolutions, no clouds, "None".
- HD Map polish (Expand, 2026-12-19, accepted from examples): less grain and sharpness at 30% strength; worn roads, concrete and
  overgrowth stay. `tools/hdmap/mix_hd_sets.py 0.3 <new package>` mixes the old maps (HD-Map 0.2.4) with the full polish (HD-Map 0.3.0,
  `build_hd_sets.py`, rejected at 100%), mip levels included. Another strength: example first (`example_strength.py`). Check:
  `check_mix.py`. Keep both packages in `reports/`. `check_hd_sets.py` and `compare_light.py` fit the 0.2.4 builder (git) only.
- A key lowers a raised 3D PDA (Expand, 2026-12-16): **MCM** `hpio/lower_pda_key` (R). Not the aim key (right click is used in the map)
  and not Esc or the PDA key (2.1.2, crash). Why R: `docs/notes.md`, "Lower key".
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
30 Expanded PDA Statistic, 35 PDA Relations Redesign, 40 PDA Notes, 50 Expanded Notification Sounds, 60 Map Zoom, 65 Waypoint and Map Pins, 70 HD Map, 71 HD Map Redux X Meadow, 80-99 Fatal Error,
100 Living Devices patch. Folder numbers are not the page order.

- Installer: `tools/installer/make_fomod.py` writes `src/fomod/*.xml` (edit its table, never the XML) and must run again
  after a version change; `tools/installer/pictures.py` draws the pictures. Pages exist once per language; files install
  through conditions that check language + option, so a hidden page installs nothing.
- 10: `ui_pda_map_tasks.script` is ours now (from PDA My Tasks2). Its `pda.set_active_subdialog` hook is added on
  `actor_on_first_update`: Fatal Error's own hook (on_game_load) doesn't call earlier ones for `eptTasks`.
- Givers: `pdax_task_giver.script` remembers the NPC of the open dialog for tasks given without one (save key
  `pdax_task_givers`). Never write `task_giver_id` itself. **Fixed**, no MCM. Details: `docs/notes.md`, "Task givers".
- 10 and 11 are separate installer options, both on, each works alone (Expand). 12 holds `pdax_tasks` (rules, map spots, `show_on_map`,
  time texts), `pdax_task_giver`, the reward message and the Better Tasklist MCM page (also the rules for Contacts); 11 has its own page. 10 checks for `pdax_contacts.script` (without it its buttons act at once);
  `pdax_tasks.show_on_map` uses the tasklist's sub tab when `ui_pda_map_tasks.script` exists, else switches to the game's map tab.
- Contacts (11): `ui_pdax_contacts` (window, replaces `ui_pda_contacts_tab.get_ui`), `pdax_contacts` (people, save
  key `pdax_contacts`), `pdax_dialog` (conversation), `pdax_tasks`. Every remote finish and cancel goes through a
  conversation there. **MCM** `pdax_contacts/nearby_radius` 20-300 m (68), `turn_in_item_tasks`. Phrases: edit
  `tools/contacts/phrases.txt`, then run `make_lines.py`, never the XML. Suite: `pdaxct`. Rules, fixed values:
  `docs/notes.md`, "Contacts".
- Reward hook: `news_manager.relocate_money` is swapped during the task callback, payments stay untouched, because Yellow Stash
  Chance reads them through `dialogs.relocate_money`. It also wraps `xr_effects.pmap_compensate_*`: keep those names.
- 20: no "Cancel tasks" section (Expand), also without 10 and 11. Its backend (`pda_taskboard_cancel`, `tcd_cancel_details`) still ships, unused.
- 20: the redesign's `pda_16.xml` is left out on purpose: identical to base GAMMA's (293 iTheon) and it would replace Fatal Error's.
- 60: the engine reads `max_zoom` only from game.ltx at start, so the script rewrites our DLTX file
  `mod_game_pdax_map_zoom.ltx`; no runtime change of engine configs.
- 35: replaces `ui_pda_relations_tab.get_ui`, so `pdax_pda`'s caption removal
  only matters without it. Layout and colours **fixed**; no MCM. Marks: `tools/make_relations_marks.py`.
- 65: **MCM** `pawsys/pawgen/` (Catspaw's names; one `icon_<key>` switch per pin icon); pin = optional name + description + one of ten icons; details: `docs/notes.md`, "Waypoint and Map Pins".
- 80 is installed only with "Fatal Error: Yes": its `mac_mcm.script` is a full copy of Fatal Error 1.7.9.6's launcher
  (its MCM texts are copied in `st_pdax_fe_launcher.xml`).
- Lower key (`pdax_pda.script`): presses the bound reload action; keys other mods send meanwhile are dropped with
  **MCM** `hpio/lower_pda_key_alone` (on). `docs/notes.md`, "Lower key".
- Contacts map marker: spot type `pdax_contact_location` of our own (`modxml_pdax_contacts_spot`, VIP picture), never the game's VIP type.
- Better Tasklist hides the cancel list of the standalone "Custom iTheon's PDA Taskboard Gamma" (not in GAMMA) only without our part 20.
- No panel behind the tab buttons (Expand): `modxml_pdax_header` (00) moves the game's panels away, our own XMLs have none above y 87. **Fixed**.
- Map top, language change while playing, Active Task UI Enhancements' counter, 3t buttons: **fixed**; details in
  `docs/notes.md`, "Layout details".
- Text fit (20): options are `pda_taskboard/text_fit_*`; `moved_from` in `taskboard_text_fit_mcm` brings old values over.
- Notes icon: `tools/make_notes_icon.py`.
- Item notifications (00, `pdax_news_items`; Expand): wraps `news_manager.relocate_item` ("in" and "out"; not while
  talking) and draws the item's icon over the dimmed game picture in `on_news_received`. **Fixed**, no MCM.
- Tests: `tests/unit` (reward, map zoom, lower key, MCM tree, task givers, contacts and their conversations, header panels with the real DXML parser).

### Pictures (01-09)

- 09 Scanline style: KVMA-like scanlines and saturation .65 baked into copies of the 01 and 02 sheets (`tools/scanlines.py`,
  run again after either sheet changes).
- Sniper picture `ui_inGame2_Odin_vistrel`: no reticle in the picture; 06 draws it (MCM `crosshair`,
  `crosshair_opacity`). Details: `docs/notes.md`, "Sniper reticle".
- **MCM** `hpio/` (every option except the HD pictures): switches `quest_pictures`,
  `offline_portraits`, `frames`, `notify_frames`, `pda_frames`, `crosshair` (all on), `notify_frame_style` "bevel" / "plain" (bevel), `portrait_scale` 0.5-3 (2),
  `brightness` 60-220 (140), `crosshair_opacity` 20-100 (60). `00 Core` (`hpio_mcm`, strings) is always installed;
  the page lists only installed parts; without the core the parts stay off.
- Painted HD pictures only (Expand, 2026-12-16). `hand_watch`, `device_torch_nv_1/2`, `rioc_*`: our own models after
  GRIP's icons; `guitar_a`, `harmonica_a`: the game's models, fixed up (`tools/quest-items/models.py`; `docs/quest-pictures.md`).
- **Fixed**: frame corner colours (`taskboard_icon_frames.script`). Notifications: the bevel (default) shows a dark triangle over the game picture, accepted (Expand, 2026-12-17). Contacts portraits: plain frame, no cut corner.
- Notification pictures: the engine crops wide ones; `pdax_news_items` (00) shows them whole. **Fixed**. Don't redraw
  the pictures for that (Expand, 2026-12-17). The message history keeps the engine crop.
- 04 also frames Contacts portraits, Encyclopedia pictures, our statistics tab and the message history (MCM `pda_frames`); details: `docs/notes.md`, "PDA frames".
- 04 also frames the task cards of PDA My Tasks (wraps `pda_map_tasks_row:Fill`; MCM `frames`); a squad giver gets
  its first member's portrait (`offline_portraits`).
- 04 and 05 are independent scripts on the same cards: each acts once per picture; 05 keeps the cut texture rect.

- Storyline compass: `tools/story_compass.py`; put it in again after a full rebuild (`docs/notes.md`, "Rebuild").

Generators: `tools/` (01, 09), `tools/quest-items/` (02), `tools/frames/` (04), `tools/scope.py` (06), `tools/npc-map/` (08).

## Dependencies and conflicts

- 03, 05, 06 need 20. 08 needs `29- Dux's Innemurable Characters Kit`. 80-99 need Fatal Error 1.7.9.6.
- Replaces the mods listed in the readmes. Load below the taskboard mods, Fatal Error, Living Devices and Redux X Meadow.
- Profile `Claude Test` (2026-12-16): no file of ours replaces a winning file of another mod, apart from the merged ones
  (textures not checked).

## Related installed mods

- Immersive Tasks (ours, optional): 10 shows `imt_core.task_info(task_id)` below the task's description.
- Yellow Stash Chance (ours): wraps `task_manager.task_callback`, `dialogs.relocate_money`.
- active-task-ui-enhancements-v0.3.0: `atue_counter.set_pos`, `atue_journal.DEFAULTS`.
- fatal-error-1796test: `mac_mcm.script`, `pda_16.xml`, its `pda.set_active_subdialog` hook.
- 293 iTheon, 478 lizzardman, 463 Tasks QoL Pack: base GAMMA taskboard files replaced or patched by 20.
- UI Rework G.A.M.M.A. Style: message layout that 07 scales. Living Devices v1.6: replaced by 100.

## Open items

- In game: only suite `pdaxct` (all 15 scenarios PASS on 2.5.4) and the lower key (works in Expand's game) are tested.
  Everything else from 2.0.0 to 2.6.3 is not, the MO2 installer included; what to check per version:
  `docs/history.md`, "Open in-game checks".
- Quest pictures: all fetch and corpse quest items are done (2.6.1, accepted by Expand). Other task types (multifetch, delivery, fate, stash, scanner): audit not done.
- Review 2026-12-17 (`docs/reviews/2026-12-17-2.5.6.md`): findings 4 and 7 open.
- MO2 live link `PDA Expanded - 10 Better Tasklist (Claude live)` needs links for 11 and 12 too.
- Merged mods' folders archived in `D:\Claude Mods\_retired-mods`. Their MO2 live mods `PDA Notification Sounds` and
  `SoC style PDA statistic window (Claude live)` point at nothing: Expand removes them. GitHub repos unchanged.
- GitHub: `expand0501/pda-expanded`, public (Expand, 2026-12-16); 2.1.6 is a prerelease.
- Installer pictures: game screenshots (`src/fomod/images/shot_*.jpg`, 1280x700, shared by EN and RU; one picture per option, a FOMOD plugin cannot show more) for tasklist, contacts, taskboard, sounds (MCM), statistic, relations, notes, zoom, Living Devices and the far-away portraits; the rest are drawn by `tools/installer/pictures.py`. Missing real shots: `docs/installer-screenshots.md`.

## More detail

- `docs/notes.md`: art decisions of the 01 pictures, lower key, task givers, Contacts, sniper reticle, layout details. `docs/npc-portraits.md`, `docs/quest-pictures.md`.
- `docs/history.md`: open in-game checks per version, test runs, changelog of HD PDA Notification Icons.
- `docs/parts/<old folder>/`: the merged mods' last `CLAUDE.md` (`overview.md`), changelog, notes, test plans.
- Their generators (paths changed, not run since): `tools/notes/`, `tools/relations/`, `tools/waypoints/`, `tools/hdmap/`
  (HD-Map package: `build_hd_sets.py`), `tools/fatal-error/` (writes to `reports/` in the old layout; copy into 80-99 by hand).
