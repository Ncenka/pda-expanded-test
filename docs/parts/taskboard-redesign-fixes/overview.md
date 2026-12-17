# Taskboard Redesign Fixes by Expand

Goal: one patch mod for the third-party "PDA Taskboard Redesign" (`PDA_Taskboard_Redesign_v1.3-test`, not base GAMMA).
Merge (2026-12-16) of `taskboard-redesign-text-fit`, `-fetch-text-fix` and the new `-cancel-details`; those three
are retired. Icon frames and offline portraits are NOT here: they live in `hd-pda-icons-overhaul` (options 03-06).
Four parts, each its own script (log tags `[TaskboardTextFit]`, `[TFX]`, `[TCD]`), all installed in `on_game_start`:

## Files
- `taskboard_text_fit.script` + `_mcm.script` + `ui_st_taskboard_text_fit_mcm.xml` (MCM id `taskboard_text_fit`, kept
  from the old mod so saved values survive): text fit. Defaults must match `DEFAULTS`.
- `tfx_fetch_text.script`: fetch text. `tcd_cancel_details.script` + `ui_st_taskboard_cancel_details.xml`: cancel list
  details and popup size (no MCM, always on, Expand 2026-12-16).
- Version in `mod.json`, both readme titles + history, every script header, the MCM and cancel-details text files.

## Part 1: text fit
- Target (verified in the redesign's `ui_pda_taskboard_tab.script` + `configs\ui\pda_taskboard_16.xml`):
  `pda_taskboard_tab:DrawCategoryList()` fills `self.category_items[category] = category_list_element` (fields
  `category_name_label` x50 w88 letterica18 one line, `category_count_label` x116 w24 right-aligned: the name box runs
  under the counter). `:DrawTaskList()` fills `self.task_items` (list of `task_list_element`, fields `npc_info`
  100x30 complex letterica16 centered, `card` with `npc_name`, `npc_community_name`). `task_list_element:RefreshCard`
  (task variant arrows) sets `npc_info` text again.
- We wrap those three class methods (luabind class tables, same pattern as GAMMA mods patching
  `ui_inventory.UIInventory`): original first with all args, all results returned, then fitting under `pcall` (one
  log line per failing method, so a bug of ours can't break the taskboard). Installed once in `on_game_start`.
- Base GAMMA's taskboards (293 iTheon, 478 lizzardman) have no `category_items`/`task_items` tables → the hooks run
  but do nothing. A missing method/class → logged, that part off.
- Measuring = the engine's own metrics on the label itself: `AdjustWidthToText` (one line, `SizeOf_`) and
  `AdjustHeightToText` (complex mode, lines × font height). Sizes are read from the controls (layout-agnostic); size,
  mode and text are restored/set at the end.
- Category: box narrowed to end `COUNT_GAP` before the counter text (counter text width measured; it is
  right-aligned). Steps: as is → letterica16 one line → wrapped (every word must fit, height ≤ box) → engine ellipsis
  (`SetEllipsis`, one-line mode only). Text with `%c` colour codes stays complex mode (font step only).
- Giver: faction line = "Faction: community" if it fits one line, else community (cut + "..." if needed); Expand
  2026-12-03: keep the "Faction:" word, it has its own line so dropping it never helps the name. Candidates
  "name\nfaction line" → (long_name 2) "name" alone; last resort = name cut to one line + "..." (+ faction line). `\n` = the 2 characters backslash+n (X-Ray complex text). Name/community cleaned
  like the redesign's `compact_text`.
- Cost: only on list rebuild / variant switch (≈ 20–40 labels, a few measurements each, longest-name cut ≤ ~40
  measurements). Nothing per frame.
- Wrap margin (verified in `UILines.cpp` ParseText, single-byte font branch): complex mode breaks a line when
  `width + next char + width('o') > box width`, so one-line checks for wrapping labels use `box_w - width("o")`
  (`wrap_limit`). Without it names like "Сержант Чернопрудов" passed the check but wrapped in game (Expand's test,
  2026-12-03). No save data; safe to add/remove mid-game.

Settings: Fixed (script constants): `COUNT_GAP` 4, `MIN_BOX_WIDTH` 24, `FIT_SLACK` 0.5, `ELLIPSIS` "...", fallback font
letterica16 (`GetFontSmall` = tiny stat font, unusable).

## Part 2: fetch text
- No MCM, no strings, no replaced files. Wraps `pda_taskboard.get_long_task_description`: while the original runs,
  `dialogs._FETCH_TEXT` holds the item saved for the task (`load_var(db.actor, task_id.."_fetch")`), then the old value
  is restored. Tasks without a string item keep the original behavior. Log tag `[TFX]`.
- Cause (verified in code, not yet in game): the redesign formats the description with the global `dialogs._FETCH_TEXT`
  (`pda_taskboard.script:858`), written by every fetch setup (`tasks_fetch.script`, mod 463 Tasks QoL Pack), while the
  title uses the per-task var. Why the global is stale at that moment is unknown (inference: board code paths that
  call the function without a fresh setup, `pda_taskboard.script:430,675`).
- Count ("x N") is not added to the description (the original never did).

## Part 3: cancel list details and popup size
- No MCM: both features always on (Expand, 2026-12-16). Fixed constant: `POPUP_BOTTOM_GAP` 6 (script).
- Hooks (originals always run first, our part under pcall, log tag `[TCD]`, installed once in `on_game_start`):
  `pda_taskboard.get_cancel_task_card` fills `card.body` (the card text under the title) by task family:
  fetch = item + count + carried amount (`pda_taskboard_fetch.find_fetch_item`); bounty / delivery = name, faction,
  location, item from `load_var(actor, task_id)` (`target_id`, `target_comm`, `lvl_target`, `item_1_sec`); other
  families fall back to the redesign's `card.extra_details`.
  `pda_taskboard_tab:ShowDetailsPopup` / `HideDetailsPopup` resize the popup: measured once per hover with
  `AdjustHeightToText`, between its XML height and the bottom of the tab.
- Strings: `st_tcd_*` in `configs\text\{eng,rus}\ui_st_taskboard_cancel_details.xml` (rus = cp1251).
- Not shown: stash counters of fetch tasks (nearby / all stashes).

## Dependencies and conflicts

- Requires PDA Taskboard Redesign (v1.3-test). Base GAMMA's iTheon taskboard has none of the hooked functions: every
  part logs and stays off. Replaces the three retired mods: disable them.
- Profiles: `Claude Test` has the redesign enabled and winning over iTheon (293) and lizzardman (478); `G.A.M.M.A`
  has no redesign.

## Related installed mods

- PDA_Taskboard_Redesign_v1.3-test: patched mod. 463 Tasks QoL Pack - Serious: writes `dialogs._FETCH_TEXT`.
- HD PDA Icons Overhaul (ours): 03-06 wrap the same `DrawTaskList`, `RefreshCard` and `build_task_card`; all chain.

## Open items

- Not tested in game (any part). Text fit: categories (eng + rus) incl. "Отмена заданий", giver lines with long
  ranks, variant arrows, each MCM option. Fetch text: several fetch quests, hover each "i": item matches the title.
  Cancel list: a fetch, a bounty and a delivery task (3-4 lines fit); long popup grows inside the tab.
- Not checked: stash counters on cancel cards of fetch tasks (left out).
- No GitHub repository yet (ask Expand: public or private).
