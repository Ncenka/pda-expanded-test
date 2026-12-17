# SoC style PDA statistic window by Expand

Goal: Shadow of Chernobyl PDA features in GAMMA: death counter, detailed kill statistics (mutants by kind, people by
faction + rank), encyclopedia read marks (unread white, read gray). Requested by Expand 2026-11-19. Shipped readmes:
`src/README_EN.txt`, `src/README_RU.txt` (cp1251). Log tag `[SoCPDA]`.

## Decisions (Expand, 2026-11-19)
- Kill details are shown in **our own "Statistics" tab** that replaces the engine tab (the engine's `CUIRankingWnd`
  rows are plain text, not clickable). MCM switch back to the engine tab (`socpda/socpda_stats/stats_tab`).
- Death counter imitates Invictus without permadeath: counts every real death, survives save loading.

## Files
- `scripts/socpda_core.script`: settings (`DEFAULTS`, `OPT_PAGE` = MCM page of each option), kill tracking, deaths,
  save data, rows for the UI, read-mark storage.
- `scripts/socpda_stats_tab.script`: the tab window + `pda.set_active_subdialog` wrapper.
- `scripts/socpda_guide.script`: encyclopedia patches.
- `scripts/socpda_mcm.script`: MCM (id `socpda`, pages `socpda_general`, `socpda_stats`, `socpda_guide`).
- `configs/ui/socpda_stats.xml`: tab layout, geometry copied from vanilla `pda_ranking_16.xml` (vanilla
  `pda_ranking.xml` only includes the `_16` file; script tabs use 1024x768 coordinates with the 16:9 layout, like
  the encyclopedia tab).
- `configs/text/{eng,rus}/ui_st_socpda.xml`: MCM + UI strings, generated once from one table (rus cp1251); edit by
  hand now, keep cp1251.

## Open items / to test in game
- Immersive mode (untested in game): layout with/without deaths, hints, rankings panel position, kill seen at
  close range / unseen grenade kill + body search, rank reveal on search, unknown mutant until butchered,
  switching the mode with a detail list open, old save (v6) load -> "before install" rows.
- Everything is untested in game (0.1.0). Check: tab opens (2D and 3D PDA), arrows open/close lists, Back button,
  hints, rankings list scrolls, achievements show, money/time values, deaths after death + reload, level change keeps
  kills, new game resets, mid-game install row, encyclopedia colors and category colors, unlock of a new article stays
  white, MCM in eng/rus.
- `CUI3tButton` arrow textures `ui_inGame2_pda_Filtr_arrow_right/left` (vanilla relations tab uses them).
- DART (Dynamic Aspect Ratio Tweaks) upscales PDA fonts per XML file name; it is disabled in both profiles. Our XML
  is not scaled by it.
- Optional later: death counter row in the engine tab via DXML when our tab is off.

## Version
Current version: `mod.json` (`versionFiles` lists every file that carries it). Version notes: `CHANGELOG.md` and
`docs/history.md`, "Version".

## More detail (read only the section the task needs)
- `docs/notes.md` (design details, technical findings): "How it works (verified in code 2026-11-19 unless marked)"; "Detail list placement and money found (0.9.0, player suggestions relayed by Expand 2026-12-02)"; "Achievements in immersive mode, revival list (0.11.0, Expand 2026-12-03)"
- `docs/history.md` (versions, build progress, test runs, regression plans): "Version"; "1.0.7 regression checks"; "1.0.8 artefact counter"; "1.0.9 Fatal Error compatibility"; "Storms and death details (1.1.0)"; "Statistics panels (1.1.1)"; "1.1.3 review fixes and regression checks"
