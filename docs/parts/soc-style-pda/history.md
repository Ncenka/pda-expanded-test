# SoC style PDA statistic window: history

Version notes, build progress, test runs and regression plans, moved from `CLAUDE.md` on 2026-12-08.
New entries: a dated section at the end. Read only when a task needs the past.

## Version
In `mod.json`, both readme titles + history, the three script headers, both text files (comment line).

- 1.0.3 (2026-12-03, built; run automatically, see the end of this item): `on_revived` called the local `inc_by` declared ~100 lines below it, so
  it resolved as a nil global: Lua error on every finished revival with Revival System 1.1.0 (**verified** in Revival System's
  autotest run 20261203-093846), no revival details counted, and the error stopped the `revival_system_on_revived` event for
  handlers registered after ours (axr_main calls them in one loop). `inc` / `inc_by` moved above it; the other scripts were
  scanned for locals used before their declaration: none. Test: Revival suite scenario `revived_event` with this source
  live (in `Claude Test` the installed `SoC_style_PDA_statistic_window_by_Expand_1.0.1` must be off; the old link
  `SoC-style PDA (Claude live)` already points at `src\gamedata`).
  Run 20261203-095031 (Revival suite, `Claude Test`, this source live): `revived_event` PASS, no `socpda_core` error; the
  runner's handler (registered after ours) got the event. Not yet checked by Expand in game (Statistics tab, hint).
- 1.0.4 (2026-12-04, released, confirmed in game by Expand): stashes and boxes merged into one money-found row (see "Detail list placement and money
  found").

## 1.0.7 regression checks
- Open each of People Killed, Wounded Helped and Enemies Surrendered with at least one faction. One click opens its ranks and the next closes them. An empty list is inconclusive.
- Pick up two money items in quick succession (e.g. payouts of 3 and 7 RU). The found total rises by 10 RU, and each pickup is logged separately with debug on. A cancelled pickup adds zero.
- Retake a counted artefact and take a new one in the same tick. Only the new section and the game total increase. Repeat after save/load.
- Complete a fetch task and sell a PDA in the same dialog. The delayed fetch payout increases Task Rewards once and the PDA payment does not change it. Check an immediate task reward as well.
- Implementation: the vanilla item-take handler is wrapped before the actor binder registers it. Ground money
  measures the wallet during that dispatch, and artefacts use the transition in the game's actor_artefacts table.
  The fetch effect wraps its own delay_reward callback when scheduling it. Variants with a different timer contract
  retain immediate task-reward tracking. These replace the shared ground timer, timestamp pairing and dialog-payment window.

## 1.0.8 artefact counter
- Anomaly defines pelts with the artefact engine class and the item kind i_mutant_belt. The PDA checks the
  item kind when a new artefact pickup is recorded and when loading old PDA breakdowns. The headline and
  detail summary count only tracked artefacts. The original pre-install number is shown separately and
  marked unfiltered. Show pre-install statistics (existing MCM setting) still controls that row.
- In-game check: load a save with a Flesh Hide, Pseudodog Fur and genuine artefacts in the old breakdown.
  Expect both pelt rows gone, the headline equal to the sum of genuine pickup rows, and the old baseline
  separate. Pick up a new pelt and a new artefact, then save and reload. Only the artefact changes the PDA
  count. Check a new playthrough for a zero baseline and verify the old row follows the existing MCM toggle.

## 1.0.9 Fatal Error compatibility

- Fatal Error 1.7.9.6 installs its PDA hook on `on_game_load`. Its `eptRanking` branch returns an error window
  when `tab_ranking` is false and falls through to the engine when it is allowed. It skips any earlier Statistics
  hook in both cases. The SoC hook installs on `actor_on_first_update` when Fatal Error's hook module is present.
- In MO2 profile `v33 - going even crazier`, load the save that showed the standard Statistics tab and open an
  equipped PDA that supports Statistics. Expect the SoC detail arrows with its existing MCM option on and the
  engine tab with it off. Reload and reopen to check that the hook still works. With a restricted PDA, expect
  Fatal Error's own restriction (or a hidden tab where that PDA hides it). Open Launcher and Area Map to check
  their normal routing. A restricted PDA alone cannot verify the SoC tab.
- In `G.A.M.M.A` or another profile with Fatal Error absent, enable this build and check Statistics with its
  existing MCM option on and off. This exercises the original startup path. Check a looted PDA in each profile.

## Storms and death details (1.1.0)

- The normal grid puts Deaths in the old psi-storm cell. Storms Survived combines the two vanilla counters and
  keeps their per-location lists. The existing Show Deaths option controls the Deaths cell. Immersive mode still
  hides it and shows the separate Revival System entry when the API is available.
- socpda_outcomes loads the existing socpda_deaths.ltx total and appends each new confirmed outcome to
  socpda_outcomes.log, keyed by the same playthrough id. Legacy deaths have no location or cause.
  Only actor_on_death records a death. Before-death and recent-hit callbacks supply best-effort cause attribution.
- The Seraphim camera-effector completion records a save for a living actor. Revival System uses its own
  save-backed totals and event breakdown. A rescue to safety is a completed carry to a base or other safe place.
- Psy Stress Remake logs a zombification only on its conversion message and logical zombified stage. Its health
  setter supplies the active weather event when psy health reaches zero. That context can survive the conversion
  scene ending after the weather event. The weather breakdown records context, since multiple sources can
  contribute to a terminal psy result.

### In-game checks for 1.1.0

- Open Statistics on a compatible PDA. Verify the third top cell, the combined Storms Survived total and both
  location lists, the Deaths arrow and the existing MCM / immersive layouts.
- In an isolated save, die to a known attacker and reload. Verify one new death with the matching map and cause
  and one legacy subtotal if a pre-1.1.0 death journal exists. A death without recognized evidence is Unknown.
- Trigger a Seraphim save and a Revival System recovery, including one successful carry. Verify only the matching
  survival counts advance. Test base GAMMA with the optional integrations absent.
- Force Psy Stress Remake zombification during each weather event and outside one. Verify the relevant row advances
  once, the death count stays unchanged, and reloading a zombified save does not count its faction restoration.

## Statistics panels (1.1.1)

- Emissions Survived keeps the combined weather total. Levels Visited is the second line in Level Changes.
  Achievements shows its count inside its own panel. Artefact details show the original Unlocked Articles
  guide-wide counter. Both modes use the taller panels and preserve the centered ranks when achievements
  are hidden and no detail is open.
- 1.1.2: Levels Visited is now the summary row in Level Changes details in both modes. The level-visit
  breakdown skips Fake Start and removes older entries for it when loading a save.

## 1.1.3 review fixes and regression checks

- PDA Hacking 1.23 binds the Extract click to OnSelectCommand. A successful decrement and positive wallet delta
  inside that command record the payout. Check a successful Extract, a decrypt-only click, then save and reload.
- Stock surrender attribution reads the NPC argument of the scheme that increments the counter. An unknown producer
  or a stripped stack falls back to Unknown. Check one wounded enemy, then two from different factions with the
  scheme enabled. LSZ AI Tweaks disables the scheme in v34 - fatal error mod setup and G.A.M.M.A.
- Immediate kill confirmation requires engine visibility and the existing MCM distance. Check a visible kill and
  an occluded kill within range. Search the latter's body and check for exactly one confirmation and rank reveal.
- A recent hit with an engine weapon ID identifies the weapon. Hit tracking uses the engine callback after damage
  calculations and is cleared on load, level exit, death of the target and server unregistration. Check a rifle kill
  and a grenade kill after switching to the rifle. Missing hit evidence uses No weapon / other.
- Guide options and the reset button refresh existing colors on reopen. Check both color options and the reset
  action in an already opened Guide in Sleeping Ironman and Massive Text Overhaul.
- Save data v8 stores an optional historical ID. Saves without an ID receive a fresh one. Older name-based IDs
  contribute historical journal entries only. Save once to persist the replacement ID in a migrated playthrough.
  Check two same-name saves, legacy totals on upgrade, and death persistence across two post-migration saves.

Verified on 2026-12-06: six offline LuaJIT 2.0 mock scenarios passed against the ZIP payload.
Mod-check reported zero errors and three existing dynamic string-prefix warnings. Expand confirmed in-game testing on 2026-12-06.

## 1.1.5 first autotest run (2026-12-09)

Suite `socpda` (new). Profile `Claude Test`, save `test_cordon`, `-Isolated`, `Anomaly QUARK`, live link, Russian
game text. 9 PASS, 0 FAIL, 0 UNCLEAR: `basics`, `kills`, `immersive`, `counters`, `deaths` (run 20261209-001746),
`saveload`, `guide`, `no_mcm` (20261209-002127), `tab` (20261209-002442). No Lua errors from the mod.

Stopped runs, none from this mod (verified in the logs):
- 001054: `claude_test` does not match the current spawn.
- 001530: Drop Condition Overhaul files were being edited during the launch (`lcc_always` nil).
- 001746 after `deaths`: Hardcore Saves refused the scripted save, so a stale save was loaded (runner fixed).

Not covered: a real death through GAMMA's damage balancer (the death handlers were called directly), campfire cause,
level change, trade / task / found / hacked money, surrender, wounded helped, Revival System, mid-game install,
profile `G.A.M.M.A`, looks of the tab (no usable screenshots).

Expand confirmed in-game testing of 1.1.5 on 2026-12-09.
