# Quest Item Pictures

Goal (Expand, 2026-12-13): "bring item" (not extraction) quest pictures show the exact requested item, in the art
style of HD PDA Notification Icons. A separate mod from it.
Addition (Expand, 2026-12-14): kill-mutant quests show the mutant.

## Decisions

- No MCM (fixed: installed = on). Items without a picture keep the quest's own.
- Painted style only for now. A Clean option like HD PDA Icons needs a FOMOD: ask Expand.
- Art: own 3D renders of the models the GAMMA profile loads; never GRIP icon pixels (inspiration only). Artefacts lie on one
  palm-up hand (2026-12-14, was two hands), patches as a pile, mutant parts clearly inside a zip bag or jar. Items centred, each turned left or
  right by its own hand-set angle (`TURN` in `tools/render.py`); off-centre placement was rejected.
- Weapons (Expand, 2026-12-14) lie on different surfaces a player would put a weapon on (crates, tables, metal), never ground or walls: seven 3D
  props in `tools/surfaces.py`, cycled, built at the weapon's real scale. Weapon textures are brightened (`GUN` in `tools/batch.py`).
- Artefacts (Expand, 2026-12-14): darker background and a little glow in the artefact's colour (`glow()` in
  `tools/build_sheet.py`, item-only mask from `batch.py -- item`).
- Artefact models are refined before rendering (`refine()` in `tools/batch.py`): textures 4x by Real-ESRGAN,
  subdivided surfaces, effect meshes (distortion, glow sprites, light rays) removed, lightning as light.
- Item pictures (Expand, 2026-12-14: more varied backgrounds, natural look): `sets.py` cycles real 3D surfaces, slabs and
  outdoor grounds (no longer used for items) by item group, blurred wall, four lighting moods; hides are built pelts, not the game's hide models.
- Expand's review (2026-12-15), **fixed**: bottles, cans and the canteen stand (low camera); long small kits lie across and fill
  the picture; items never on ground, asphalt or bare concrete, only where a person would put belongings; flagged models are
  our own (`tools/remade.py`), shaped after what the inventory icon shows; hides are thick folded pelts after the GRIP hide
  icons (`tools/pelts.py`, one per hide). Artefacts keep the hand over 3D grounds.
- Expand (2026-12-15): boar and chimera hides approved (first recipe, keep them); the others are flat pelts from the creature's own
  texture with its colours, fine fur and traced GRIP silhouettes (`SKIN` in `tools/pelts.py`). The cat hunt picture stands like the pseudodog.
- Expand (2026-12-15), **fixed**: cleaning kits and ramrod set are our own models laid out like their GRIP icons (Kos' GRIP,
  `ui_GRIP_repair`; reference only), lightly used, no visible rust (`tools/kits.py`; r5 = `o_cleaning`, rendered by `items.py`).
  The flashlight gets our reflector, bulb and lens (`tools/torch.py`); every blister strip has clear pockets.
- Expand's review of 2026-12-15 (HPIO 0.7.7), **fixed**: faction patches and pelts have a little blood and dust; weapons and marked
  items light wear (`tools/wear.py`, list in `tools/fixes.py`), never broken-looking; upgrade kits without tier arrows; own blisters,
  unlit joint, mirror, bag of buds and lit PDA screens (`tools/fixes.py`); chimera is our own cut-out, no longer HD PDA Icons' picture.
- Expand's review of HPIO 0.7.7 pictures (2026-12-15, HPIO 0.7.8), **fixed**: dried dark blood on pelts (patches a bit darker; `dry` in
  `tools/wear.py`), no blood in the marijuana bag, per-item `FILL` sizes in `tools/items.py`, own fracture hand, lurker tail (both after
  the GRIP icons, reference only), cyan strip and fuller sewing kit, textured sausage, Russian battery label (`tools/review.py`).
- Expand's review of HPIO 0.7.8 pictures (2026-12-15, HPIO 0.7.9), **fixed**: 40% less wear on the green-crossed items
  (end of `tools/fixes.py`; sausage: `casing()` strength), anti-rad capsules are our own smooth model (`tools/review.py`). HPIO 0.7.10: red crosses (duct tape, grease, sausage) 70% less than in 0.7.8; the grease lid's own texture is faded too (`calm()`).
- One texture sheet, one mip level (see HD PDA Icons). Texture id `qip_<section>`.
- Mutant art (Expand, 2026-12-14): in the look of HD PDA Icons' own mutant pictures: portrait over a blurred game location, painted
  (`art()` of its `compose.py`). Where that mod already shows the species, its picture is used as it is (`REUSE` in `tools/mutant_compose.py`:
  bloodsucker, burer, snork, zombie; the controller is its cut-out over a village, Expand 2026-12-14). Full scenes at one world scale (`tools/mutants.py`) were replaced by this;
  size still shows: tushkano whole beside a barrel and a crate, the pseudogiant only its face. No picture for rats. The poltergeist is
  invisible in game, so never its model (Expand, 2026-12-15): own render of lightning and lifted things in a dark room (`tools/poltergeist.py`), after Expand's reference (`tools/art/poltergeist.png`). Psysucker running.
- Script `zzz_quest_item_pictures`: sets `tsk.icon` from the two fetch title functors, stands in for
  `task_manager.task_ini` around the "Needs:" message, wraps `pda_taskboard_cards.build_task_card`
  (the taskboard reads icons from the ltx).

- Scope reticle over a kill target's face on taskboard cards (Expand, moved from Icon Frames 2026-12-14):
  `zzz_quest_item_pictures_scope`, `ui/qip_scope.xml`, `textures/ui/qip_scope.dds` (`tools/scope.py`). Aim point = middle of
  the task picture (Expand, 2026-12-14). **Fixed**: always on; `setup_bounty_task` cards with a face.
- Mutant quests: keys `hunt_<species>`. Assault hunts read the species of the given squad (most numerous); one-target
  story quests are a table in the script. Clear-the-map quests keep their own picture (several species).
  The species read from a squad is saved in pstor `<task>_qip` (`{squad_id, kind}`): the squad dies before the quest ends.
  `<task>_fetch` can be a number (DRX money quests).
  Hooks: `task_objects.CGeneralTask.give_task`, `CGeneralTask.get_icon_name`,
  `tasks_assault.postpone_for_next_frame`.

## Rebuild

`python tools/stage.py` (fills `reports/pda-items/gd/`), then per script
`external/blender/blender.exe --background --python tools/<render|other|held|parts>.py -- [mask] <names>`
(each set with and without `mask`; `held.py` names: `patches`, `patches_<faction>`; then `batch.py -- item`), then `python tools/build_sheet.py`
(covered pictures and sections: `tools/items.json`).
Other items: `python tools/list_fetch.py <profile>`, `list_visuals.py <profile>` (writes `missing_visuals.json`; the covered
models are in `tools/item_visuals.json`), `stage_batch.py <profile> item_visuals.json`, Blender on `tools/items.py`
(plain and `-- mask`; scenes `sets.py`, hides `pelts.py`, own models `remade.py` after `python tools/card_faces.py`). `tools/contact.py` makes a review sheet. The generated files are copied into HPIO option 02.
Mutants (before `build_sheet.py`): `python tools/mutant_stage.py`, Blender on `tools/mutant_portraits.py`, `python tools/mutant_compose.py` (after Blender on `tools/poltergeist.py`)
(needs HD PDA Icons' `render/comp`).
Weapons and artefacts: `python tools/stage_batch.py <profile>`, then `upscale_af.py`, `batch.py` (plain and `-- mask`) over
`tools/visuals.json` (world model per section, from the profile's configs; `wpn_ak74` is added in `batch.py`).
Artefacts stand over 3D grounds (`tools/ground.py`: meadow, forest floor, gravel, cracked earth, swamp; cycled). Needs HD PDA Icons' `reports/pda-hd` (its `prep.py`),
`external/unpacked/anomaly`. Denoiser off.

## Related installed mods

- 463- Tasks QoL Pack: `tasks_fetch.script` (fetch setup, functors, "Needs:" message).
- PDA_Taskboard_Redesign: `pda_taskboard_cards.script`, `pda_taskboard.script` (card icons).
- `taskboard-redesign-icon-frames` (ours, 0.5.0+): frames and black-and-white target on the same cards.
- Job to Done - Redone: `task_manager.script` (creates `CGeneralTask`).

## Open items

- Mutant pictures: 18 species, art approved by Expand (2026-12-14); script not tested in game. Sheet is 4096x4096, 416 places, 242 used.
- `tools/mutants.py` is unused (old full scenes): ask before deleting.
- 0.3.0 not tested in game.
- Vanilla ISG patch world model shows the Monolith emblem; our picture uses the ISG emblem (ecologist model, second atlas). Removing the mod with a saved picture task: unknown (missing texture id).
- Coverage (profile `Claude Test`, 2026-12-14): 347 keys have a picture. Since 2026-12-18 no fetch item is
  missing (334 of 334, `tools/quest-items/list_fetch.py`).
- Guitar and harmonica are the game's models. Guitar: a reversed back copy that Cycles draws, hidden by `cull()`. Harmonica:
  its UVs lie in an empty texture area, so `harmonica_skin()` gives it new UVs and maps.
- Corpse quest items (Expand, 2026-12-18, accepted): `rioc_sid_item_1` grey case, `rioc_sid_item_2` blue case,
  `rioc_duty_item` handheld, `rioc_ecolog_item` open field case, shaped after their GRIP icons. No lettering, seals or
  faction marks on them: the first versions had them and were rejected.
- `docs/missing-pictures.md` is the older list (before HPIO 0.6.0).
- 0.4.x pictures not yet judged by Expand; lurker hide tile has a darker patch from its texture. Dog tail weakest (bag film mutes it).
- Side finding, unverified: `sim_default_monolith_trader_task_4` and `..._greh_..._4` pass `8:12` where a count and
  sections are expected.
- Repository not created on GitHub (ask public/private).
