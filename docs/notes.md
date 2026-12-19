# Notes: picture generators and art decisions

Moved here from the retired mod `hd-pda-notification-icons` on 2026-12-16 (its tools are in `tools/`, its git history in the
archive folder `D:\Claude Mods\hd-pda-notification-icons\retired-mod-folder-2026-12-16`). Paths below are relative to this mod; `pack.py` writes the Painted sheet
and `zzzz_hdpni_icons.xml` straight into `src/01 HD pictures/gamedata`. After changing a sheet, run `tools/scanlines.py` (09).

## Art decisions (from HD PDA Notification Icons)
- No scripts, no MCM, no replaced files: one new sheet `textures/ui/ui_hdpni_icons.dds` and one description
  `configs/ui/textures_descr/zzzz_hdpni_icons.xml` that redefines the vanilla texture ids. The engine loads every
  `textures_descr/*.xml` (`MainMenu.cpp`) and the last definition of an id wins (`UITextureMaster.cpp`), hence `zzzz_`.
- Covers the 83x47 ids of `ui_actor_newsmanager_icons` and `ui_icon_news_trx`, 9 achievement ids (121x121, square), 5
  `ui_iconsTotal` ids and 41 task picture ids of `ui_npc_unique_4` / `ui_icons_mlr` (`tools/task_ids.json`, made by `tools/task_ids.py`
  from the task ltx of vanilla and gamma-main; task icons of installed mods were not collected). Left out: `ui_inGame2_upgrade_unavailable` (not a picture), blank ids `ui_icon_news_deth` / `_all`,
  the faction ids `ui_inGame3_ico_*` / `4_ico_*` themselves, Meeker and Griffith (portrait mods).
- **One mip level on purpose**: with mips, `texture_lod` >= 2 halves the loaded size while the rects stay in full-size
  pixels, so every icon would show the wrong area. Because of that the size is 3x (252x143), not 4x: less aliasing at 1080p.
- Achievement and faction pictures are cut from the larger versions the game has (121x121, 127x56). No corner brackets or frames
  on any picture (Expand, 2026-12-13, 1.2.0: our frame mod draws its own); the originals' frames are inpainted or cropped (`lib.py`).

- 25 item ids too blurry to upscale are Blender renders of vanilla Anomaly models on game textures (`tools/render_items.py`,
  scene per picture; `SAME` in `tools/sheet.py` = ids that share one). Same subject as the original where a model exists;
  changed: Radiotechnika (radio, wire, boards), leatherman (the game's model is the closed pouch), PDA (Anomaly's model).
- The renders get a painted look in `tools/style.py` (2D): background moved towards the colours of the original's border (`TINT` in `sheet.py`), item in
  its own hue with strokes and dark contours (Expand's request 2026-12-13: closer to the original pictures).
- Each item scene has its own background surface, a game texture close to what the original shows (Expand's request
  2026-12-13); only money, case and PDA pictures share one between their ids.
- Suit pictures: actor models frozen in the game motion `cut_scene_idle_0` (crossed arms, Expand's pick 2026-12-13).
- 33 pictures Expand marked as bad (2026-12-13) are not upscales any more: `tools/render_people.py` (cut-out renders of characters,
  Mi-24, bloodsucker, hill) + `tools/compose.py` (backgrounds from game pictures, larger versions of the subject, level maps, all per id).
  `sheet.py` takes `render/comp/<id>.png` first. Recognizable faces matter most: use the character's own model, painted look kept light
  (`art()` in `compose.py`: strokes, contours, colours towards the original; a quarter of the unpainted picture stays. Expand's request 2026-12-13).
  Vano and Flint have no model in Anomaly (their `ui_actor_portrets` pictures, half upscaler, half plain). The drone has no model: built in the script.
  Who is who was matched by eye (Uncle Yar in `Zamanchiviy_biznes`, Garik in `Razgovor_s_glazu_na_glaz` are the least sure).
- **One style only** (Painted). The old mod also had a Clean style (unpainted, `--clean`); removed on 2026-12-16 with its code. Its sheet and code are in the archive `D:\Claude Mods\hd-pda-notification-icons\retired-mod-folder-2026-12-16`.
- 23 task pictures Expand crossed out in 1.2.1 were made anew in 1.2.2: game models (`render_people.py`, `render_items.py`) or larger
  game pictures; signs, outlines and arrows are drawn after the painting (`TOP` in `compose.py`). The originals' pseudo-text and
  green status dots are dropped on them.
- `Odin_vistrel` (sniper task): own render, hooded stalker in a half mask, standing, no weapon (Expand, 2026-12-15), painted, with the
  kill-target overlay reticle of HD PDA Icons Overhaul drawn after the painting.
- "ГРЕХ" on the Absolver picture is drawn with a font in `compose.py`.
- Names on the Freedom, Duty, Monolith, Army and Renegades patches are drawn with fonts in `tools/patches.py` (Expand's request
  2026-12-13: readable text); the first two and Renegades take the emblem from `act_faction_badges_tfw*.dds` (textures_act).
  Freedom reads "ВОЛЯ" as on the game's own patch (Expand's pick).

- Touch-ups after Expand's 12 notes on the Overhaul 1.0.0 sheet (2026-12-16; he wants the old pictures kept and only the marked flaw fixed, not rebuilt): `tools/marked2.py` draws over the old picture
  (`base()` = old compose / item render / upscale): two straight steel bars crossing at the vault door's hub, leaflet and trunk-ring lines on the palms, compass cards drawn on the dial plane (homography `dial_H`, in perspective; the papers' compass gets a clean face and needle), seams between the
  tools of the Swiss knife, bushes and grass on the hill, the old housing block behind the target silhouette carried on from its own straight lower floors with a broken edge, the word centred on the Sin patch. Supplied by Expand and used as they are
  (`<work>/given`): Otryad_Skat, Evakuatsiya, PD_WishfulThinking, the 12 patches (light painted look). Sakharov = the model of `yan_stalker_sakharov` (`render_people.py`, `sakharov_task`).
  Not confirmed: the red "12" on his sheet stands on `ui_icons_face_controller4`, not on the patches.

## Rebuild
Work folder `reports/pda-hd` (generated). Needs `external/unpacked/textures_ui` (textures_ui.db0) and `external/realesrgan`.
1. `python tools/prep.py`  2. in the work folder: `realesrgan-ncnn-vulkan.exe -i in -o out -n realesrgan-x4plus -s 4 -m <models>`
3. Item renders: `external/blender/blender.exe --background --python tools/render_items.py -- <picture name>`, one per run;
   then once with the name `masks` (item silhouettes, light run; names after it = only those). `python tools/stamp.py` first for `bar_darklab_documents`.
   Needs `external/unpacked/anomaly` (meshes (only `meshes/monsters`), meshes_weapons/dynamics/actors, textures, textures_actors/concrete/metal/stone/weapons dbs).
   Keep the denoiser off (Expand says the PC crashes are fixed, 2026-12-13).
4. Marked pictures: `blender.exe --background --python tools/render_people.py -- <names>` (dict `S`, several per run), then `python tools/compose.py [id part]`; faction patches: `python tools/patches.py [id part]`; 2026-12-16 touch-ups: `python tools/marked2.py` (needs `render/masks/swiss_knife.png`).
5. `python tools/pack.py` (`tools/sheet.py` = before/after contact sheets), then `python tools/scanlines.py`.
6. Storyline compass (`ui_iconsTotal_storyline`, our own model rendered in Blender by `tools/story_compass.py`; Expand, 2026-12-18: few details, no glint, not cartoony): `pack.py` doesn't know its ids, so put it in
   again after a full rebuild with `tools/put_picture.py` (one picture into a finished 01 / 02 sheet), then run `scanlines.py`.

## Lower key

- Lower key (`pdax_pda.script`): Lua can't unzoom the PDA, so it presses the bound kWPN_RELOAD (or kWPN_FUNC with `g_simple_pda` off)
  through `level.press_action`, from a time event and after a log `flush`. 2.1.2 did it inside `on_before_key_press`; crash cause not proven
  (no log, no dump). Expand (2026-12-16): F10 only reloads, F11 hides the HUD. With 2.1.5, R puts the PDA away instead of lowering it, although the log
  says `PDA lowered=true` right after our key press. 2.1.6 logs 2 s of PDA state and keys after the press (remove once solved).
  Log of 2.4.0 (2026-12-17): Escape is pressed from inside our F10 press, before any other handler sees F10; sender not found in the profile
  (no press of Escape or kQUIT in the enabled scripts but MCM's `open_to`). 2.5.0 (`press_alone`): `level_input.on_key_press` is swapped for the
  duration of our press, so F10 skips `on_before_key_press` and any other key is dropped and logged with a traceback.
  Log of 2.5.4 (2026-12-17): the Escape comes from MCM Keybind Overview v0.9.18 (`kb_overview_mcm.script:3443`): its shortcut is F10, it
  sees our F10 in `on_key_press` (the PDA is not in `_GUIs`) and calls `ui_mcm.open_to`, which presses kQUIT. 2.5.6 removed the 2 s watch
  and the traceback; one log line per dropped key stays.
- Why R (MCM `hpio/lower_pda_key`): Expand's setup gives R to AmmoCheck One Key, the game's reload is on F10, and
  AmmoCheck's `focuses_pda` didn't lower the PDA.

## Task givers

- Some dialogs call `give_task(id)` without the NPC, so `task_giver_id` is nil (5 of 41 tasks in a log, e.g.
  `lttz_ll_find_doctor`, `devushka_1_give`). `pdax_task_giver.script` wraps `task_manager.CRandomTask.give_task` and
  remembers the NPC in the open dialog (new tasks only, saved in `pdax_task_givers`), for display and the level /
  faction groups (Expand, 2026-12-16). Never write `task_giver_id` itself: `giver_dead` checks and rewards read it.
- Unknown giver: `ui_pdax_giver_unknown`, a painted render like the 01 pictures, not a flat symbol (Expand, 2026-12-16;
  `tools/make_unknown_giver.py`).

## Contacts

- 2.2.0, part 11 since 2.4.0 (Expand, 2026-12-17). `pdax_tasks` holds the task rules shared with the tasklist.
- Every remote finish and cancel goes through a conversation, with the game's texts. Storyline and blocked tasks, and
  item tasks with **MCM** `turn_in_item_tasks` off, get an invitation to come; the NPC answers "where" (then "Check
  location" opens the map) and "coming" (2.5.4).
- The tasklist acts directly only in Warfare or with a PDA model without the tab. No cancel button for tasks that
  can't be cancelled.
- **MCM** `pdax_contacts/nearby_radius` 20-300 m (68; Expand, 2026-12-17). **Fixed**: 7 days, list update 5 s while
  open (its checkbox is kept in `axr_options.ltx`, `pdax_contacts/refresh`).
- Phrases: Expand rewrites them himself in a later version. Mockup: `reports/contacts-mockup` in the workspace.

## Sniper reticle

- `ui_inGame2_Odin_vistrel` (Expand, 2026-12-17; 2.4.0): black and white, no reticle in the picture; 06 draws it on
  taskboard cards, the tasklist and notifications. Notifications fade children by replacing their alpha, so they use
  `qip_scope_<20..90>.dds` with the opacity baked in (`tools/scope.py`); found by its texture rect in the 01/09 sheet.
  Not in the message history (XML).

## Layout details

- Notification pictures: the engine crops them to the box in UI units (16:9: 25% of the width); `pdax_news_items` (00)
  shows wide ones whole. The pictures themselves are fine, don't redraw them (scales; Expand, 2026-12-17). The message
  history has the same engine crop, not changed.
- Map top (2.5.4): `modxml_pdax_header` starts the map at y 156 in place of 149 and shortens it, bottom unchanged. The
  vertical scroll bar's length is the engine's (`scroll_bar.xml`), so it ends 7 units lower.
- Language change while playing (2.5.4): our cached windows are dropped on `on_localization_change` and built again.
  The game's own Encyclopedia caches its window too and keeps the old texts until a save is loaded; not ours.
- Active Task UI Enhancements: `ui_pda_map_tasks` moves its counter to 43, 101 while it is at that mod's default place
  (its MCM values).
- 3t buttons: a Lua `SetWndSize` doesn't resize their background (engine), so buttons get XML nodes of their own size
  (`btn_<w>x<h>` in 11).

## Waypoint and Map Pins

- 65 (from `paw-lite`, 2.1.0): **MCM** `pawsys/pawgen/`; file names, MCM id and save keys are Catspaw's. Removed on purpose:
  HUD markers, hotkeys, cartography, ping, autotag. Related: 329 Fair Fast Travel, 413 Milspec PDA, UI Rework (patches
  both windows by control name: keep the hidden `check_*` controls), 287 Massive Text Overhaul. Reviews: `docs/reviews/`.
- Pins (Expand, 2026-12-19; from 2.7.0): fewest sprites of the original. A pin has an optional **name** (label above it,
  modded exes only), an optional **description** (the game's map hint; none, no pop-up) and an **icon**. Right-click map,
  "add pin" opens the window; the pin exists after OK. Ten icons, one `ui_icons_paw.dds` of 256x256
  (`tools/waypoints/make_pin_sheet.py`; list in `catsy_paw_mcm.pin_icons`): **MCM** one switch per icon (all on); the last
  icon saved is the next default (save key `pawdata.last_icon`, **fixed**). No colours, lock, label switch, icon sets,
  HUD indicator, stash conversion. Textures from the original that are gone: `paw_hud_assets`, `ui_icons_paw_body_marks`,
  `mcm_screenpos_preview`; windows use vanilla textures only. Old saves: a pin with an icon we no longer ship gets
  `paw_pin_redmodern32`; the removed spot names stay defined in `map_spots_paw_pins.xml` as aliases of it (the game loads a
  saved spot by name before any script runs).
- `tools/waypoints*strip.py` made the files from Catspaw's original; since 2.7.0 they are edited by hand and the generators
  are history only (they would bring the removed parts back). `tools/waypoints/paw_sheet_demo.py` draws a labelled sheet.

## PDA frames

- 04 also frames the Contacts portraits (NPC frame) and Encyclopedia pictures (double line; achievement articles: notches at two
  opposite corners) after Expand's choice B/C (2026-12-16); MCM `pda_frames` (on). Pieces by `tools/make_pda_frames.py`. The statistics tab of our `soc-style-pda` (leaderboard: NPC frame, achievements: notched ring) is framed too
  (2026-12-16, wraps `socpda_stats_tab:InitControls/OnOpen`; not tested in game). The engine's own Statistics tab is built from XML: not framed. Message history: `modxml_zzz_hpio_log_frames.script`
  adds the notification frame as `auto_static` children of the picture node (DXML; MCM `pda_frames`, applies after a load).


## HD Map polish

less grain and sharpness at 30% strength; worn roads, concrete and
  overgrowth stay. `tools/hdmap/mix_hd_sets.py 0.3 <new package>` mixes the old maps (HD-Map 0.2.4) with the full polish (HD-Map 0.3.0,
  `build_hd_sets.py`, rejected at 100%), mip levels included. Another strength: example first (`example_strength.py`). Check:
  `check_mix.py`. Keep both packages in `reports/`. `check_hd_sets.py` and `compare_light.py` fit the 0.2.4 builder (git) only.

## Installer pictures

game screenshots (`src/fomod/images/shot_*.jpg`, 1280x700, shared by EN and RU; one picture per option, a FOMOD plugin cannot show more) for tasklist, contacts, taskboard, sounds (MCM), statistic, relations, notes, zoom, Living Devices and the far-away portraits; the rest are drawn by `tools/installer/pictures.py`. Missing real shots: `docs/installer-screenshots.md`.


## Picture decisions

- Painted HD pictures only (Expand, 2026-12-16). `hand_watch`, `device_torch_nv_1/2`, `rioc_*`: our own models after
  GRIP's icons; `guitar_a`, `harmonica_a`: the game's models, fixed up (`tools/quest-items/models.py`; `docs/quest-pictures.md`).
- **Fixed**: frame corner colours (`taskboard_icon_frames.script`). Notifications: the bevel (default) shows a dark triangle over the game picture, accepted (Expand, 2026-12-17). Contacts portraits: plain frame, no cut corner.
- Notification pictures: the engine crops wide ones; `pdax_news_items` (00) shows them whole. **Fixed**. Don't redraw
  the pictures for that (Expand, 2026-12-17). The message history keeps the engine crop.
- 04 also frames the task cards of PDA My Tasks (wraps `pda_map_tasks_row:Fill`; MCM `frames`); a squad giver gets
  its first member's portrait (`offline_portraits`).
- 04 and 05 are independent scripts on the same cards: each acts once per picture; 05 keeps the cut texture rect.

- Storyline compass: `tools/story_compass.py`; put it in again after a full rebuild (`docs/notes.md`, "Rebuild").

