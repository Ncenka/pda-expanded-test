# History of HD PDA Notification Icons (retired, last version 1.2.4)

The overhaul's own changelog is `CHANGELOG.md`.

## Open in-game checks (moved from CLAUDE.md, 2026-12-18)

- Pin rework (65, 2026-12-19, not built, not tested): add-pin window (name, description, icon button + chooser grid; the
  chooser buttons carry no 3t state textures: check they are clickable and look right), name label above the pin, hover
  hint only with a description, per-icon MCM switches, last icon = next default, old save with removed icons (alias spots),
  waypoint window on the vanilla background, UI Rework G.A.M.M.A. Style active (it moves our hidden `check_*` controls).
  The description field is single-line (edit box).
- 2.6.3 (search information of Immersive Tasks): not tested in game. Check: the list with one bounty in each difficulty and one
  location task; the text matches the map marker's hint, also after a load; without Immersive Tasks nothing changes.
- 2.6.2 (compass, taskboard): not tested in game. Check: the PDA taskboard shows the worn field compass for "Recover Sidorovich's
  Shipment" before it is taken, the case after; storyline tasks in Better Tasklist show the same compass.
- 2.6.1 (quest item pictures): not tested in game. Check: take "Recover Sidorovich's shipment", Petrenko's and Sakharov's
  corpse quests; the item's picture (`rioc_*`) shows on the taskboard and in the quest messages, with and without the
  scanline option (09). Fetch quests for guitar, harmonica, hand watch and NV headlamps show the new pictures.
- 2.6.0 (Expanded PDA Statistic): not tested in game. Check: loot a PDA from a corpse, "PDAs picked up" goes up once;
  drop and re-pick it, no second count; hand it to a trader, nothing changes; old by-faction data still shows in its own
  section. Money "Other bonuses": goes up for payments from other mods (a mod that buys items, a quest reward outside
  the task board); does not move on a normal trade, a task reward, a late fetch reward or PDA hacking. Both languages.
- 2.5.11: quest item models `guitar_a`, `harmonica_a`, `hand_watch`, `device_torch_nv_1/2` (`tools/quest-items/models.py`).
  All 8 fetch items that had no picture have one now.
- 2.5.9 (2.5.8 hook): not tested in game. Corpse quests (`tasks_recover_item_on_corpse`) take the picture of the spawned
  item (`zzz_quest_item_pictures`, `corpse_item`).
- 2.5.7: not tested in game. Check: taskboard cards match their tasks (picture, title, text), MCM `lower_pda_key_alone`
  on and off, delivery card labels in both languages, receiver +1 from Off.
- 2.5.6: not tested in game. Check: Contacts "Show on map" marker, lower key still works.
- 2.5.4: all 15 `pdaxct` scenarios passed (2026-12-17), the new Contacts answers included. Not tested in game: map gap,
  language switch, Back to Launcher, plain frame, taskboard without the cancel section; looks by eye.
- 2.5.0 to 2.5.3: lower key works in Expand's game (2026-12-17). Not tested: tabs without the panel, counter place, MCM
  values after the move.
- 2.4.0: all 15 `pdaxct` scenarios passed (2026-12-17, over two runs). Looks (icons, reticle, buttons) not checked by eye.
  Since then the MO2 live link `PDA Expanded - 10 Better Tasklist (Claude live)` no longer holds Contacts and the task rules.
- 2.2.0 (Contacts): all 9 scenarios of suite `pdaxct` passed on 2026-12-17. Open: checks by hand. 2.2.1 (restock time
  for service people only, stronger row highlight; Expand, 2026-12-17) is not tested in game.
- 2.1.6 (compass, chimera, key log) and 2.1.5 (remembered givers, unknown-giver picture): not tested in game.
- 2.0.0 to 2.1.0: nothing tested in game, the MO2 installer included. The lower key was checked in the engine source only.
- Merged mods' folders were archived in `D:\Claude Mods\_retired-mods` on 2026-12-17 (Expand, with git).
- The Clean picture style was dropped (Expand, 2026-12-16), its code removed from `tools/`.

## Test runs of PDA Expanded

### 2.5.4, 2026-12-17, suite `pdaxct`, run 20261217-135800

All 15 scenarios PASS (138 checks, no FAIL or SKIP). Installed 2.5.4 (parts 10, 11, 12 match `src`), profile
`Claude Test`, save `claude_test`, Anomaly QUARK. No Lua error from this mod; the two distinct "File not found" errors
come from `footstep_script` (Audio Expansion). `log-triage.ps1` lists 16 "FATAL blocks": inference, false matches on
mod lines saying "Fatal Error". Not covered: language switch, Tasklist decoration, map gap, Back to Launcher, frame
shape option, Taskboard section removal, the lower key; nothing checked by eye.

### 2.4.0, 2026-12-17, suite `pdaxct`, run 20261217-104411

Rerun of the two FAILs below, after fixing the runner. Installed 2.4.0, profile `Claude Test`, save `claude_test`,
Anomaly QUARK. `no_contacts` PASS (5 checks), `no_tasklist` PASS (4 checks). Both earlier FAILs were test bugs. The log's
FATAL blocks and two footstep "File not found" errors repeat on every load, as in run 094509 (not from this mod).

### 2.4.0, 2026-12-17, suite `pdaxct`, run 20261217-094509

Installed `PDA_Expanded_by_Expand_2.4.0`, profile `Claude Test`, save `claude_test`, Anomaly QUARK. 13 PASS, 2 FAIL, 0 UNCLEAR.
- `no_contacts`: test bug (verified). The Fatal Error part (`expand_fe_task_turn_in`) wraps `OnTurnIn`, so the runner does not find
  `contacts_available`. The case without Better Contacts stays untested.
- `no_tasklist`: map tab not reached from Contacts. Likely test bug (inference): the runner opens Contacts with `SetActiveSubdialog`,
  so the tab control stays on Tasks and `SetActiveTab("eptTasks")` does nothing.

### 2.2.0, 2026-12-17, suite `pdaxct`, run 20261217-062603

Profile `Claude Test`, save `claude_test`, Quark (`AnomalyDX11AVX.exe`), installed ZIP (`PDA_Expanded_by_Expand_2.2.0`, Better Tasklist files
equal to the source). 7 PASS, 2 FAIL, 0 UNCLEAR, no crash.

- PASS: `basics`, `list`, `finish`, `story`, `items`, `items_on`, `cancel`.
- `no_giver`: the unknown giver part passed. FAIL `dead_replies`, `dropped`: test bug (inference). The runner called `open_task` with Contacts
  already shown, so the old conversation stayed; in play the buttons are on Tasks. The runner now goes back to Tasks first.
- `saveload`: test bug (verified). No save was written (`claude_autotest` still dated 2026-12-13): Hardcore Saves caches its switch, and the runner
  did not send `on_option_change`. An old save was loaded. The runner now sends it and refuses to load a stale save.
- Run 20261217-063842 (same build, profile and save; runner fixed): `list`, `finish`, `story`, `cancel`, `no_giver`, `saveload` all PASS, no Lua error of ours.
  The fixed `no_giver` and `saveload` pass, which confirms both test bugs.
- Screenshots (`reports/pda-expanded-shots`, 3D PDA not raised): layout as in the mockup, Russian lines fit, map marker on the NPC's spot (by eye).
  Differences: "restock in 48 h" also on ordinary stalkers; the fill of the selected row (`CLR.select`, alpha 20) is hardly visible.
- Untested: real clicks, Russian text fit, statistics tooltip, Warfare, a PDA without the tab,
  other factions, 4:3.

## 1.2.4

- The scope on the sniper picture is drawn again with straight, even lines, a little stronger than in 1.2.3.

## 1.2.3

- The scope marks over the sniper picture of kill quests are much fainter, in both styles.

## 1.2.2

- 23 blurry or unclear task pictures made anew, in both styles: artefacts, documents, the Monolith, the power plant, the
  Brain Scorcher, the brain lab, the flash drive, the controller, the chimera, the mutant, the bridge and others. The
  small signs on them (crosshair, shield, "no power", "i") are sharp; the unreadable text and the green dots are gone.

## 1.2.1

- Four weak task pictures redone: the stash bag, the blue case, the bridge and the evening view.

## 1.2.0

- 41 more task pictures in high resolution (portraits, mutants, task schemes, the "100 Rentgen" sign), in both styles.
- The corner lines and the frames of the original task pictures are removed from all pictures.

## 1.1.0

- The installer offers two picture styles: Painted (as before) and Clean, the same pictures without the painted effect
  (no brush strokes or contours, softer colours). Everything else is the same in both.

## 1.0.1

- Readable names on five faction patches: Freedom ("ВОЛЯ", as on the game's own patch), Duty, Monolith, Army and
  Renegades. Freedom, Duty and Renegades also use the larger patch pictures the game has, so the emblems are sharper.

## 1.0.0

- First stable release. Same pictures as 0.7.4.

## 0.7.4

- Bloodsucker hunt picture: back to the one from 0.7.1 (spread tentacles), with a dark shadow where the mouth is.

## 0.7.3

- Bloodsucker hunt picture redone: long fangs over a dark bloody mouth, red tentacles hanging from it, pale skin, dark
  eyes, darker background.

## 0.7.2

- Bloodsucker hunt picture: the bloodsucker has an open mouth with teeth, and is shown closer.

## 0.7.1

- Research group picture: three hooded stalkers with blacked-out eyes, like the original, instead of three bare heads.
- Bloodsucker hunt picture: a bloodsucker with spread tentacles instead of a cut-off jaw.

## 0.7.0

- The 33 pictures replaced in 0.6.0 have a painted look and colours closer to the originals, like the item pictures.
- Every picture has corner lines: added to the 5 trader / stalker portraits and the 9 square achievement pictures.

## 0.6.0

- 33 pictures that looked wrong after upscaling are replaced: recognizable faces (Beard, Sultan, Vano, Cardan, Flint,
  Sidorovich, Barkeep...), crashed Mi-24 helicopters, drone, hostage, sentry, mutants, maps, emission, Compass artefact.
- The ribbon on the Sin emblem reads "ГРЕХ" again.

## 0.5.0

- The four Duty and Freedom suit pictures ("completed tasks for...") show a stalker standing with crossed arms, head
  included, instead of a headless T-pose.

## 0.4.0

- Item pictures have varied backgrounds inspired by the originals (diamond-pattern orange, peeling plaster, tiles, tread
  plate, brick, corrugated metal, sand, rubble, wire mesh...) instead of the same few surfaces.

## 0.3.0

- The 25 item pictures have a painted look (brush strokes, dark contours, stronger colours) and backgrounds in the
  colours of the original pictures.

## 0.2.0

- 25 blurry item pictures are now renders of the game's own 3D models: ammo, medkits, food, suits, money, cases,
  gauss rifle, grenades, PDA, laptop, tools, backpack, electronics and knives.

## 0.1.0

- First version: 145 notification pictures at about 3x resolution.
