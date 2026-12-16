# NPC Portraits Fix

Base GAMMA's `29- Dux's Innemurable Characters Kit - DuxFortis` adds ~2300 sim NPC profiles for new models with no
portrait art; their `<icon>` is a faction emblem (`ui_inGame3_ico_<faction>`). It shows in dialogs, PDA contacts and
the PDA taskboard (`PDA_Taskboard_Redesign` reads `se_obj:character_icon()` for bounty targets). This mod swaps
those icons for the closest existing portrait of the same faction ("approximate faces", Expand's choice
2026-12-03 over rendering real portraits).

## How it works
- **verified** Engine (`specific_character.cpp:271-307`): when a profile is first loaded it calls
  `_G.CSpecificCharacterInit(id, data)` and takes `data.icon` (and every other field) back. dxml_core of the modded
  exes (engine copy, GAMMA 0.9.5 and dev2) defines it and fires the public callback `on_specific_character_init`;
  base GAMMA's Black Market uses the same callback. We register it in `on_game_start`, which runs before A-Life
  loads (`alife_simulator.cpp:72-77`).
- **verified** The icon is not saved (`CSE_ALifeTraderAbstract::m_icon_name` is filled from the profile), so
  install/remove mid-playthrough is safe.
- **inference** Profile data is cached per process (`CSharedClass`), so changes need a game restart, not a save load.
- **verified** The Dux profiles can't be patched by DXML (`dxml_core` skips `gameplay\character_desc_general.xml`,
  which includes all `character_desc_general_*.xml`), and a duplicate profile id is a fatal error
  (`xml_str_id_loader.h:186`).

## Files
- `src/gamedata/scripts/dux_npc_portraits.script`: the callback, table loader, faction fallback. Log tag `[DNP]`.
- `src/gamedata/configs/plugins/dux_npc_portraits.ltx`: generated table, `[models]` (model -> portrait) and
  `[fallback]` (emblem -> 8 portraits, for models added later). Never edit by hand.
- `tools/build-map.ps1` (not shipped): reads vanilla `reference\anomaly-1.5.3\configs` + winning files of each MO2
  profile (default: active + `G.A.M.M.A`), keeps portraits whose texture id exists in every profile and whose profile
  id has `sim_default` (no story NPCs). Score: shared name parts (IDF) + same head class (exo / mask / open, +3)
  - 0.6 x rank distance - 0.25 x earlier uses of the portrait - 1.0 when borrowed from another faction.
  Report: `reports\npc-portraits-fix-map.csv`. Rerun after Dux or portrait mods change, then bump the version.

## Version
Appears in: `mod.json`, script header, ltx header (written by build-map), both readme titles.

## Decisions (keep)
- 2026-12-03 renamed by Expand before release: "Dux NPC Portraits" -> **NPC Portraits Fix** (folder and repo
  `npc-portraits-fix`, zip `NPC_Portraits_Fix_by_Expand_<v>`). Internal names stay (`dux_npc_portraits.script`,
  `plugins\dux_npc_portraits.ltx`, tag `[DNP]`, autotest suite `dnp`): invisible to players, tested code unchanged.
  The old MO2 live link `Dux NPC Portraits (Claude live)` points at the old folder: Expand re-links
  (`tools\link-mod.ps1 -Mod npc-portraits-fix -Apply`) and removes the old one.
- Same faction folder only, except Renegade also uses Bandit portraits and ISG also uses Soldier portraits (their
  own pools are 5 and 12 portraits; vanilla gives their sim NPCs bandit / military faces). Monolith (13) and
  Sin (9) stay own-faction.
- No MCM: purely cosmetic, and a toggle could only apply after a game restart. Remove the mod to get emblems back.
- Fallback by emblem for models missing from the table, chosen by a hash of the model name (stable).

## Tests (`tools\autotest`, `-Suite dnp`, runner `zzz_claude_autotest_dnp.script`)
Expected portraits come from the runner reading the shipped ltx itself. Save `claude_test`, profile `Claude Test`,
live link `NPC Portraits Fix (Claude live)`.
- `basics` (first scenario = fresh game process): script header has the version; ltx has 2310 `[models]` and 10
  `[fallback]` lines; `[DNP] loaded 2310 model portraits` logged; no `[DNP] cannot open`; scan of every stalker
  server object: no `ui_inGame3_ico_*` icon left, NPCs whose model is in the table have that portrait (>= 95 %;
  the 8 models shared with non-Dux profiles keep their own portrait), online NPCs' game object icon = server icon.
- `spawn`: 2 NPCs of every `sim_default_<faction>_<0..4>` section (10 factions, 100 NPCs) created and released in
  the same step (never online): no emblem, table portrait where the model is in the table.
- `after_load`: the `basics` scan after a save load in the same process; logs whether the hook ran again
  (tests the "cached per process" inference). UNCLEAR when too few NPCs have a table model.
- Not automated (Expand, by eye): the pictures in dialogs, PDA contacts and taskboard bounty cards look right.

## Test results
- 2026-12-03, 0.1.0 live link, profile `Claude Test`, save `claude_test` (Truck Cemetery), `Anomaly QUARK`
  (AnomalyDX11AVX, modded exes 2026.11.21), run 20261203-001523: 0 FAIL, 3 UNCLEAR (15 checks passed), 0 Lua errors.
  - **verified** The engine loads all profiles at game start: the hook ran once, replaced 2337 emblem profiles
    (0 by fallback). After a save load in the same process it did not run again and icons stayed replaced:
    profiles are cached per process (restart needed after install; the readme says so).
  - **verified** No emblem left on 6 stalkers in the save and on 100 freshly spawned NPCs of 10 factions.
  - UNCLEAR (runner, **verified**): 0 NPCs matched a table key by `se:visual_name()`, even freshly spawned ones,
    so the per-model portrait check never ran; the save held only 6 stalkers. Runner now logs samples and a census.
- 2026-12-03, same setup, run 20261203-001834 (runner with samples): same counts, 0 FAIL, 0 Lua errors.
  - **verified** `se:visual_name()` fails on server stalkers (pcall error -> nil), so the per-model check can only
    use online NPCs (`get_visual_name()`); the save has 50 people with a portrait, 6 alive stalkers, none online.
  - **verified** 97 of 100 spawned NPCs carry a portrait from the table (the rest: non-Dux profiles with their own
    portrait). Runner since has `spawn_table_share` (>= 80 %) as a real check; not run yet.
  - Untested then: that each model got exactly its table portrait (needs online NPCs). Covered since by `online`.
- 2026-12-03, suite extended (`logic`, `taskboard`, `online`). Run 20261203-005119 (same setup): **6 of 6 PASS**,
  33 checks, 0 Lua errors, 0 FATAL. 98/100 spawned NPCs carry a table portrait; 50/50 taskboard bounty icons
  (`z_taskboard_bounty_variants` `target_icon`) are portraits = the NPC's own icon; 22/22 online NPCs have their
  model's table portrait. Earlier runs of `online`: 96/96 model checks over 5 repeats (run 20261203-004832).
  - **verified** test setup, not the mod: in 1 of 5 repeats 7 of 30 spawned squadless NPCs were removed from A-Life
    (not offline) by another system; in run 20261203-004413 none came online (no diagnostics then, cause
    **unknown**). `online_count` now needs 10 online.
  - **verified** another mod: run 20261203-004656 crashed in `revival_system_theft.script:354` (Revival System live
    link edited during the run by another session; `revival_system_buyback` not there yet).
- Not run in profile `G.A.M.M.A` (base GAMMA). Run 20261203-005933 there (`Anomaly (DX11)` = AnomalyDX11.exe, modded
  exes 2026.11.27, save `claude_test2`, `-Isolated`) crashed at game start before any of our code ran (**verified**,
  stack: `slaxml.script:116` `r_close` in DXML include parsing for Milspec PDA's `modxml_map_spots_milpda.script`,
  then `tasks_placeable_waypoints` `ParseFile("map_spots.xml")`). Rerun with QUARK was not done; Expand released
  1.0.0 without the base GAMMA run.
- Not tested by Expand yet (pictures by eye).

## Open items
- 176 of 2310 models get a portrait with another head type (mostly exo -> open face).
- No GitHub repository yet (local git only); public/private not decided.
