# Changelog - SoC style PDA statistic window by Expand

- 1.1.5 (2026-12-09): deaths by people are listed per faction of the killer (for example Stalkers (Military)).
  Campfire deaths have their own cause instead of Anomalies. Deaths recorded by earlier versions keep their causes.
  Autotest 2026-12-09 (`Claude Test`): 9 of 9 scenarios passed; real deaths and looks not covered.

- 1.1.4 (2026-12-08): death causes work with GAMMA's damage balancer, which applies hits itself: mutants,
  anomalies, campfires and psy attacks no longer show as Unknown cause. A Revival System knockdown keeps its cause
  across a carry to another level. Deaths from before 1.1.0 show as their own row in the location and cause lists.
  A failure while working out the cause can no longer stop other mods' death handlers.

- 1.1.3 (2026-12-06): counts PDA Hacking payouts from the Extract command, attributes supported
  surrenders to the actual NPC, and uses hit weapon IDs when available. Immersive mode confirms kills from
  engine visibility or a body search. Guide colors refresh after changing MCM settings. Legacy outcome IDs
  remain readable while new outcomes are recorded under a separate saved campaign ID.

- 1.1.2 (2026-12-05): moves Levels Visited to the Level Changes detail menu in both modes and excludes the
  Fake Start staging map from the breakdown, including on existing saves.

- 1.1.1 (2026-12-05): renames the combined weather counter to Emissions Survived. Moves Levels Visited into
  Level Changes, Achievements into its panel, and Unlocked Articles into Artefacts Detected. Expands the lower
  panels in both modes.

- 1.1.0 (2026-12-05): combines survived emissions and psi-storms into one grid entry. Deaths moves into the grid
  with location and cause breakdowns, Seraphim saves, Psy Stress Remake zombifications by active storm, and
  optional Revival System outcomes. Earlier death totals carry over without a breakdown.

- 1.0.9 (2026-12-05): restores the SoC Statistics tab on PDAs that support it in Fatal Error 1.7.9.6.
  Fatal Error's PDA restrictions still apply.

- 1.0.8 (2026-12-05): mutant pelts are excluded from new PDA artefact pickups and from older saved breakdowns.
  The PDA headline counts tracked artefacts, and the historical pre-install figure is shown separately as unfiltered.

- 1.0.7 (2026-12-05): faction ranks expand in Wounded Helped and Enemies Surrendered. Ground money is counted
  per pickup, artefact details follow the game's first-pickup record by item ID, and delayed vanilla/GAMMA
  fetch payouts are measured in their own timer callback. Other dialog payments are excluded from task rewards.

- 1.0.6 (Expand, 2026-12-04): money found has two rows: "On bodies" (Russian "На трупах") and "In boxes, stashes
  and on the ground" ("В ящиках, тайниках и на земле"; ground pickups from 1.0.5 go here, the separate ground row is
  gone). With the PDA Hacking mod installed: row "Extracted from hacked PDAs" ("Взломано с ПДА") = money paid by its
  "Extract" command (not part of "Money found").

- 1.0.5: money picked up from the ground was not counted (only money taken in a search window was): smashed boxes
  drop money items on the ground, and the "Miser's skull" artefact (G.A.M.M.A. Artefacts Reinvention) throws money
  out around a victim. New row "Picked up from the ground" (Russian "Подобрано с земли"), also counted in "Money
  found" and "Biggest find". Reported by Expand with screenshots.

- 1.0.4: fix + change: money found in boxes went to "In stashes", so "In other boxes" always showed 0. The mod told
  stashes from boxes by `treasure_manager.caches`, but GAMMA (G.A.M.M.A. Rare Stashes Balance) puts nearly every
  inventory box in that table. Stashes and boxes are now one row, "In stashes and boxes" (Russian "В тайниках и
  ящиках"); saves from 1.0.3 and older add their "In stashes" sum to it. Reported by Expand.

- 1.0.3: fix: Lua error `socpda_core.script:269: attempt to call global 'inc_by' (a nil value)` on every finished
  revival with Revival System 1.1.0 (`revival_system_on_revived` event). `on_revived` used the local `inc_by` declared ~100
  lines below it, so it resolved as a nil global: no revival statistics (cause, savior, level) were counted, and the error
  stopped the event for the mods registered after this one. `inc` / `inc_by` now sit above it. Found by the Revival System
  autotest (run 20261203-093846, profile `Claude Test`).

- 1.0.2: deaths / times brought back take a free cell of the upper table when there is one (immersive mode:
  boxes smashed hidden -> "Times brought back" in the last cell, with its arrow) instead of the bottom bar. Normal mode
  uses all 16 cells, so the death counter stays in the bottom bar.

- 1.0.1: renamed to "SoC style PDA statistic window" (Russian: "Окно статистики ПДА в стиле ТЧ"), zip
  `SoC_style_PDA_statistic_window_by_Expand_<version>.zip`. No code changes; repository stays `soc-style-pda`.

- 1.0.0: first public release, no code changes (same as 0.11.0).

- 0.11.0: MCM "Show achievements in immersive mode" (`imm_achievements`, on): immersive mode keeps the achievements
  panel and counter; off = hidden and the rankings move to the middle as before. Bottom bar laid out from the shown
  entries (achievements, levels, articles, deaths / times brought back: 2-4 slots). "Times brought back" gets an
  arrow: how (Revival System's own totals), why you went down (cause), who helped (savior name), carried to (level),
  from the `revival_system_on_revived` event (registered when `aaa_revival_system.revivals` exists). Revivals before
  they were recorded show as "before install" (`base_rev`, set from the totals on the first update).

- 0.10.0: immersive mode: "Times brought back" in the bottom bar where the death counter was (3 entries), when
  Revival System 1.1.0+ is installed: `aaa_revival_system.revivals()` (its own saved totals) read on each refresh;
  hint with carried to a base / another safe place / came to where you fell. Runtime-detected, looked up once.

- 0.9.0: detail lists open in the left panel (in place of the achievements), the stalker rankings stay visible
  (in immersive mode they move from the middle to the right while a list is open). Money list: money found on
  bodies, in stashes (`treasure_manager.caches`) and other boxes, biggest find: actor money when the search window
  opens (`ActorMenu_on_mode_changed` mode 4, ui_inventory "loot") vs. when it closes; container from
  `ui_inventory.GUI.npc_id`. A single money item take can't be measured: item_money's and our
  `actor_on_item_take` run in an engine-dependent order. Money items picked up from the ground are not counted.

- 0.8.0: immersive mode (MCM page "Immersive mode", off by default). Hides boxes smashed,
  achievements and the death counter; the other upper cells move up, the rankings panel moves to the middle.
  Kills count only when confirmed: seen within `confirm_dist` (`actor:see()` or in front of the camera) or the
  body searched (`npc_on_use`, `monster_on_actor_use_callback`); unconfirmed kills as one summary row. Stalker
  rank known only after searching the body; mutant kind named only once its encyclopedia article is unlocked.
  Source hints on every statistic. Confirmed counters are always tracked, so the mode can be switched any time.
  Save data version 7.

- 0.7.1: fixed: traders (class `script_trader`: Sidorovich, Forester) were counted as "monster"
  (`_g.character_community` / `alife_character_community` return it for every non-stalker class): PDAs
  delivered showed "Mutant", their tasks "No giver". Faction now read for stalkers and traders; old "monster"
  rows show as "Unknown". Fixed: fetch task rewards (paid by a 1 s timer after the task completes, through
  `dialogs.relocate_money`) were not counted as task rewards: "in" money within 3 s after a completion counts.
- 0.7.0: detail lists at time in the Zone (game time per level, flushed on save/level change; time slept from
  `actor_on_sleep` at the top), emissions and psi-storms survived (per level, from the `increment_statistic`
  hook) and money (trade: actor money before/after `UIInventory:TMode_Sell/TMode_Buy`, totals and biggest deal;
  task rewards: money gained between `actor_on_task_callback` and the `tasks_completed` increment). Upper table:
  4 x 4 equal cells (179 x 35) with a full grid; arrows 18 x 22 in every cell; the open list's arrow is drawn
  orange. Fixed: hints (death counter) went past the right edge of the PDA screen. Save data version 6.
- 0.6.0: detail lists at helicopters downed (by location; total downed with a launcher at the top), wounded
  helped and enemies surrendered (faction groups with ranks, like the people kill list; surrendered list shows
  surrendered enemies killed at the top). Surrender victim found at increment time: closest wounded enemy within
  xrs_kill_wounded's max distance not surrendered yet. Read encyclopedia articles darker gray (115 instead of 170).
  Save data version 5.
- 0.5.0: detail lists at PDAs delivered (by faction of the receiver), boxes smashed and stashes found (by location),
  artefacts (by kind of artefacts picked up, total at the top), field dressings (by mutant kind). Kill lists get a
  "By weapon" section (weapon in hand at the kill); people list shows companions lost and surrendered enemies killed,
  task list failed and cancelled tasks (the game's own counters). Attribution hooks `game_statistics.increment_statistic`
  (wrapped once). Save data version 4; counters missing in older saves start with a "before install" row.
- 0.4.0: new detail lists: completed tasks by faction of the task giver (arrow at "Tasks completed") and arrivals per
  level (arrow at "Level changes"), each with a "before install" row. Save data version 3; saves from older versions
  put the tasks/level changes counted so far into "before install". MCM "kills before install" now covers all lists.
- 0.3.1: fixed: crash when opening the people list (0.3.0 called `SetText` on a `CUI3tButton`, which has no such
  Lua method; text goes through `TextControl()`). Separator lines are drawn as frame lines: the bare texture
  `ui_inGame2_pda_line_horizontal` doesn't exist (log warning), only its frame-line parts.
- 0.3.0: people kill list grouped by faction: one row per faction with its total, click it to open/close its ranks
  (indented, low to high). All factions start closed each time the list is opened. Kills without a rank show as
  "No rank".
- 0.2.0: fixed: the engine's hidden ranking window drew its achievement/ranking hints over our tab (also over the
  kill lists, and doubled our own hints): it is now moved off screen while our tab is used and moved back when the
  standard tab is used (Expand's OK, 2026-11-20). New: hint on the death counter with the time in the Zone when the
  mod was installed (saves that got the mod in 0.1.0 don't have it); MCM button "Mark all articles unread".
  Save data version 2 (adds `base_time`).
- 0.1.0: first version. Own PDA "Statistics" tab (same statistics, achievements and stalker rankings as the engine
  tab) with a death counter (kept outside the save, survives save loading) and detailed kill lists: mutants by kind,
  people by faction and rank, plus kills from before the install. Encyclopedia read marks: unread articles white,
  read gray, categories with unread articles white. MCM: new tab on/off, deaths, kills before install, read marks,
  category highlight, old articles count as read on install, debug log.
