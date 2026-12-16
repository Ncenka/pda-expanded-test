# HD PDA Icons Overhaul

Goal: one mod with installer options instead of four PDA picture mods (Expand, 2026-12-14).

## Decisions

- FOMOD parts are **fixed** by the installed option (Expand, 2026-12-14). Defaults on: 01-04, 06, 07; off: 05, 09 (08 on since 2026-12-14).
- 09 Scanline style: KVMA-like scanlines and saturation .65 baked into copies of the 01 and 02 sheets (`tools/scanlines.py`,
  run again after either sheet changes). The sniper picture's reticle is the 06 overlay texture at 60 % (Expand, 2026-12-15).
- **MCM** `hpio/` (Expand, 2026-12-14: every option except the HD pictures): switches `quest_pictures`,
  `offline_portraits`, `frames`, `notify_frames`, `pda_frames`, `gray_targets`, `crosshair` (all on), `portrait_scale` 1-3 (2),
  `brightness` 60-220 (140), `crosshair_opacity` 20-100 (60). `00 Core` (`hpio_mcm`, strings) is always installed;
  the page lists only installed parts; without the core the parts stay off.
- Painted HD pictures only; the Clean style was dropped (Expand, 2026-12-16), its code removed from `tools/`.
- **Fixed**: frame corner colours (`taskboard_icon_frames.script`).
- 04 also frames the Contacts portraits (NPC frame) and Encyclopedia pictures (double line; achievement articles: notches at two
  opposite corners) after Expand's choice B/C (2026-12-16); MCM `pda_frames` (on). Pieces by `tools/make_pda_frames.py`. The statistics tab of our `soc-style-pda` (leaderboard: NPC frame, achievements: notched ring) is framed too
  (2026-12-16, wraps `socpda_stats_tab:InitControls/OnOpen`; not tested in game). The engine's own Statistics tab and the
  message history are built from XML: not framed.
- 04 also frames the task cards of PDA My Tasks (`ui_pda_map_tasks`, wraps `pda_map_tasks_row:Fill`; MCM `frames`), and 03's idea applies there: a squad giver gets its first member's portrait (`offline_portraits`). Not tested in game (2026-12-16).
- Script and texture names are the old mods', so a leftover old mod overrides files instead of hooking twice.
- 04 and 05 are independent scripts on the same cards: each acts once per picture; 05 keeps the cut texture rect.

## Parts (`src/<option>/gamedata`)

00 Core (required), 01 HD pictures, 02 Quest item pictures, 03 Offline portraits fix, 04 Icon frames,
05 Black and white targets, 06 Kill target crosshair, 07 Larger message portraits,
09 Scanline style (no MCM switch),
08 NPC portraits fix (no MCM switch: a change needs a game restart; map tool `tools/npc-map/`, notes `docs/npc-portraits.md`). Demo pictures: `tools/demo.py` (screenshot
`tools/taskboard_shot.png`); the reticle texture: `tools/scope.py`. Code is maintained here. The generators of the 01 and 09 sheets (Blender renders, `compose.py`, `pack.py`, ...) are in `tools/` since 2026-12-16
(`hd-pda-notification-icons` is retired and archived); `pack.py` writes into `src/01 HD pictures`. The 02 sheet's generators are
in `tools/quest-items/` (they write into `src/02 Quest item pictures`; notes `docs/quest-pictures.md`), the frame textures in
`tools/frames/`. The retired source mods are in `D:\Claude Mods\_retired-mods\`.

## Dependencies and conflicts

- 03, 05 and 06 need PDA Taskboard Redesign (v1.3-test); 04 frames notifications without it. Not in base GAMMA 0.9.5.
- 08 needs only `29- Dux's Innemurable Characters Kit` (base GAMMA; its NPCs and 248 of the 390 portraits, the
  rest vanilla); disabled in profile `Claude Test` (2026-12-14). Without it, another mod's emblem NPC could get one
  of the 10 Dux portraits in the fallback lists (missing picture; no such mod known).
- Replaces the six merged mods (the four PDA picture mods, PDA Message Portrait Size, NPC Portraits Fix): disable them.
- 07 uses DXML (modded exes); it scales whatever layout other mods leave.

## Related installed mods

- PDA My Tasks2: `ui_pda_map_tasks.script`, `pda_map_tasks_row:Fill` wrapped by 04.
- PDA_Taskboard_Redesign_v1.3-test: the taskboard scripts patched by 02-06.
- 463- Tasks QoL Pack: `tasks_fetch.script`, patched by 02.
- Taskboard Redesign Text Fit (ours): wraps the same `DrawTaskList`.
- UI Rework G.A.M.M.A. Style (`modxml_ui_pda_msg.script`): sets the message layout that 07 scales.

## Open items

- 1.0.0 confirmed tested by Expand and released (2026-12-15).
- After 1.0.0: 23 pictures of the 01 and 09 sheets fixed after Expand's notes (2026-12-16, generator `tools/marked2.py`); not released, not checked in game.
- GitHub: public `expand0501/hd-pda-icons-overhaul`; stable release v1.0.0.
- Other mods' windows that draw the vanilla picture ids unstretched would show them 3x too big. Not checked: a non-GAMMA mod redefining the same ids
  (ours wins by file name unless its name sorts later); gamma-main and dev2 spot-checked, none redefine them.

## More detail

- `docs/notes.md`: art decisions of the 01 pictures (renders, composites, painted look, per-picture choices) and the full rebuild steps.
- `docs/history.md`: changelog of the retired mod HD PDA Notification Icons (1.0.x-1.2.4).
