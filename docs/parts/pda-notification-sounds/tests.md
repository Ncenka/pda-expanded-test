# PDA Notification Sounds: in-game test suite

## 1.0.3 regression plan

- Queue a Zone news theme with its category muted, then apply Enable Off (MCM) before it is due. The original
  theme must reach the stock player exactly once. With Enable On, the same mute must suppress that call. A timer
  that never fires is inconclusive.
- In a quiet save, use the public `xr_sound.set_sound_play` path to try a stock theme followed by a customized
  theme, then reverse the order. The actor slot must retain its first sound object until completion. Repeat a
  customized theme during its stock cooldown and verify the actor slot stays empty. If background audio already
  owns the slot, retry once it clears. Verify replacement and volume on the sound object the stock player starts.
- In MCM, read the Other PDA sounds hint in English and Russian. Listen to replacement audio and check the
  relative volume by ear.

Runner: `tools\autotest\mod\gamedata\scripts\zzz_claude_autotest_pns.script` (flag `-claudepns=`, log
`claude_autotest_pns.log`, tag `[claude_autotest_pns]`). Suite `pns` in `tools\autotest\run.ps1`. Development tool, never shipped.

## What is tested and how
- **Build under test**: the installed zip unchanged (profile `Claude Test` has `PDA_Notification_Sounds_by_Expand_1.0.1`,
  identical to `src\gamedata` on 2026-11-26). No test hooks in the mod: its locals are read/replaced through the upvalues
  of its public functions (`on_game_start`, `load_settings`, `preview`, `get_categories`), only functions whose source is
  `zzz_pda_notif_sounds.script`. `basics` checks every internal the suite needs is readable (a rename = one clear FAIL).
- **Recorders** (installed after every load): the mod's upvalues `orig_set_sound_play`, `orig_play_sound`,
  `orig_dyn_send_tip`, `orig_send_task/tip/treasure` (what reaches the game), the mod's `printf` upvalue (its log lines;
  the mod caches `printf` at load, so `_G.printf` can't catch them) and the global `sound_object` (only paths under
  `device\pda\` and `pda_notif_sounds\`). In **stub mode** (all scenarios but `live`) PDA sounds that reach the game are
  recorded and swallowed and the mod's own sound objects are fake: nothing is heard, paths and volumes are read back
  exactly. NPC sounds and other mods' sounds always pass.
- **Unit calls** go to the mod's own wrappers (`w_*`), so other mods' wrappers on top (DOGMA, Taskboard, Tasks Guide Spot,
  WearableDevices, Campfire) don't take part; `basics` proves the public functions reach those wrappers (upvalue trace or
  a stubbed probe call); `live` uses the public functions with the real originals.
- **Expected values** come from the runner's own copies of `CATEGORIES`, `SOUND_CHOICES`, `TASK_CAT`, `DYN_SOUND`,
  `THEME_CAT`, `CAT_SAMPLE`, `THEME_PATH`, `DEFAULTS` and of the rules (settings clamp, theme/path/preview decision).
  `basics` compares the copies with the mod's tables.
- MCM values per scenario in memory (`SCM`); everything not under test at the defaults, debug log on (except `no_mcm`).

## Scenarios (one launch, save `claude_test`, no world setup needed)
| Scenario | Proves |
|---|---|
| `basics` | version 1.0.1 (script header), API, 42 internals, 6 wrappers installed once and reached from the public functions, tables = runner copies, `tip_category` on fixed inputs, MCM page (pages, 17 x list/volume/button, defaults, ranges, list content), every eng string, rus id parity + cp1251 + version, built-in sound files and the 8 PDA themes exist, defaults after the first update |
| `routing` | each PDA theme without context -> its category; NPC sounds / other themes untouched; `send_task` types (incl. unknown), `send_tip` senders (plain, string, rank, rep, game object = NPC, achievement), `send_treasure` (2 args kept); nested senders, context restored, stale context ignored; Zone news keys, nil key, NPC icon, unknown key untouched, cancelled news silent, MARKER + all args passed, return values passed; `utils_obj.play_sound` paths (spot, device, case/slash), non-PDA and nil untouched, volume + extra args passed |
| `settings` | invalid key -> default, volume clamp -20 -> 0, 999 -> 150, "abc" -> 100, "50" -> 50, missing values; `on_option_change` reloads; new values act at once; master switch off/on live; debug off = no lines; a sound before the settings were loaded loads them first |
| `choices` | every sound key x volume 100/50/150/0 for a theme category (direct), a theme category through `send_task` (context), two path categories (vol arg 1 and 0.5): orig / own sound (file, 0.8 x vol for themes, vol x % for paths, 2D) / silent; missing custom slot logged once and falls back; one own sound at a time (skip line), next one after it ended |
| `disabled` | master switch off from the start: themes, paths, Zone news (original sound key) and senders (no context) pass unchanged |
| `revival` | Revival System `pda_muted()` true (stubbed): default sounds, path sounds and own Zone news sounds silent with a log line, the news is still sent, the preview still plays; false: plays again |
| `preview` | "Play sample" for all 17 categories x (default, off, vol 0, alarm 150, missing custom), invalid key, unknown category, text volume, nil volume; a new sample stops the previous one; the button closure reads on-screen values (`GetCurrentValue`, right paths), else the saved value, also with no window |
| `delayed` | Zone news with timeout 2 s: no sound at once nor at 1 s, plays once at ~2 s with the chosen file/volume; default setting: the theme reaches the original after the timeout; `actor_on_net_destroy` drops a pending sound (pending, ctx, cur_snd cleared, never plays) |
| `live` | no stubs: public `send_treasure`, `send_tip` (rep), Zone news (beep_1), `utils_obj.play_sound`, `send_task` (fake task; SKIP if another mod's wrapper needs a real one) reach the right category and the real original; a replaced sound plays as a real sound object, a second one is skipped while it plays. **Audible in game.** |
| `no_mcm` | values missing -> defaults; MCM not installed (the mod's `mcm_get` sees no `ui_mcm`, own environment for that function only) -> defaults even with poisoned values; menu still builds |
| `mcm_open` | real MCM window on the Tips page, values changed on screen (`CacheValue`, not applied), the real button (`Callback_Button`) plays them, Cancel keeps the settings |
| `saveload` | overwrites the save `claude_autotest`: after the load wrappers installed once, settings reloaded, no pending sound, no context, a Zone news sound pending at the save never plays |

UNCLEAR = a check was skipped (a wrapper not provable, no achievement keys, a live call that never reached the mod).

## Runs
- 2026-11-26, installed 1.0.1, profile `Claude Test`, save `claude_test`: `reports\autotest-20261126-204616.txt` (basics) and
  `-204742.txt` (all 12). 11 PASS (basics 39 checks, routing 47, saveload 12, ...), `live` FAIL in 5 checks: test bug,
  **verified**. At default 100 % the mod passes the sound to the original (log line "(default)", original got the theme),
  and vanilla `actor_sound` (`sound_theme.script:488`) / `utils_obj.play_sound` create their own `sound_object`, which
  the runner's global recorder counted. Fixed: the recorder now counts only sound objects whose caller is a
  `zzz_pda_notif_sounds` function. Before that, `basics` failed `internals` (SOUND_CHOICES is held only by
  `get_sound_choices`, added as a root by the coordinating session). Other mods' wrappers below ours in that profile:
  xr_sound `mvg_greet`, utils_obj `aaa_revival_system`, helper `wd_comms` (expected).
- To do: rerun `live` (and `basics` as a smoke test of the recorder change).
- 2026-11-26: runner updated for 15 custom slots (`CUSTOM_SLOTS`). Run it against the next build (1.0.1 has 4 slots,
  `basics` would report `count` / missing keys); `choices` now takes 11 more keys x 4 volumes (a few seconds).

## Not automated (for Expand)
- How the sounds sound (volume by ear, custom .ogg files of players, `pda_vibrate` files).
- "Play sample" in the main menu and in the pause menu (the runner doesn't run while paused).
- Real notifications from game play (take/finish a real task, buy stash coordinates, real Zone news, map discovery, RF
  receiver of G.A.M.M.A. Economy) and the known gaps (`perk_based_artefacts`, `tasks_defense`).
- Profile `G.A.M.M.A` (base GAMMA): run `basics,routing,live` there once before a release, with its own save and `-Isolated`.
