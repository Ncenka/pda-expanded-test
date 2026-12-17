# PDA Notification Sounds by Expand

Goal: for each type of PDA notification, choose the sound (game sounds, 11 shipped sounds, 15 custom slots), mute it, or change its
volume in MCM. The notification text is untouched. Shipped readmes: `src/README_EN.txt`, `src/README_RU.txt` (cp1251).

## Files
- `src/gamedata/scripts/zzz_pda_notif_sounds.script`: all logic (log tag `[PDANotifSounds]`). `CATEGORIES`
  (id + MCM page) and `SOUND_CHOICES` (key + path) are the single source for the MCM menu.
- `src/gamedata/sounds/pda_notif_sounds/*.ogg`: the 11 shipped sounds (file name = choice key, 44.1 kHz, three
  are stereo, 9 supplied by Expand 2026-12-09). `custom_1..15.ogg` in that folder stay the player's files: never ship them.
- `src/gamedata/scripts/pda_notif_sounds_mcm.script`: MCM menu (id `pda_notif_sounds`, pages `pdans_general`,
  `pdans_tasks`, `pdans_tips`, `pdans_news`, `pdans_other`). Per category: `<cat>_snd` (list, def "default"),
  `<cat>_vol` (track 0..150, def 100) and `<cat>_test` (button, no `val`: buttons aren't in MCM's `allowed_type`, so
  no val assert); all use a shared `hint` (`pda_notif_sounds_snd` / `_vol` / `_test`). List entries use the global
  `ui_mcm_lst_pdans_<key>` strings.
- Preview: the button's `functor_ui` gets the MCM window (`exec(unpack(functor_ui), self)` passes only the first table
  element + the window, so it is a closure per category). It reads the on-screen (pending) values with
  `gui:GetCurrentValue(path, opt, v)` (read only, guarded; MCM keeps pending values in a local `opt_temp`, no public
  getter), falling back to `ui_mcm.get`, then calls `zzz_pda_notif_sounds.preview(cat, key, vol)`. That plays
  `CAT_SAMPLE[cat]` (the category's usual sound) or the chosen file as a 2D `sound_object` with `db.actor` (may be
  nil: `CScriptSound::Play` accepts a NULL object). Pausing (`pause_emitters`) only pauses existing emitters, so a new
  one should play in the pause/main menu (inference, check in game).
- `src/gamedata/configs/text/{eng,rus}/ui_st_pda_notif_sounds_mcm.xml`: MCM strings (rus = Windows-1251). They were
  generated from one eng/rus table by a throwaway script; edit both files by hand now (keep rus cp1251).

## Version
In `mod.json`, both readme titles + history, script header, both MCM text files (comment line).

## How the sounds are played (verified 2026-11-17, keep)
- The engine plays no sound for news (`CActor::AddGameNews` -> `ReceiveNews` -> `AddIconedPdaMessage`, no sound).
  All PDA notification sounds are Lua:
  - `xr_sound.set_sound_play(AC_ID, "pda_*")`: themes `pda_tips`, `pda_task`, `pda_alarm`, `pda_news`,
    `pda_welcome`, `pda_beep_1/2`, `pda_communication_lost` (`script_sound.ltx`, class `actor_sound`, volume 0.8,
    one actor sound at a time via `can_play_sound[0]`, files in `theme.sound`).
  - `utils_obj.play_sound("device\\pda\\...")`: actor_menu `set_notification`/`set_fade_msg` (ZCP pda "spot
    discovered"), TB RF receiver of G.A.M.M.A. Economy (`pda_sos`, `pda_guide_2`, `pda_alarm`), DAO article notice.
- Senders: `news_manager.send_task(actor, type, tsk)` (pda_task), `send_tip(actor, news_id, timeout, sender, ...)`
  (pda_tips; sender `rank_change`/`rep_change`, achievements = key of `game_statistics.actor_achievements`),
  `send_treasure` (pda_tips), `dynamic_news_helper.send_tip(msg, header, timeout, showtime, sender, sound, icon_by)`:
  sound nil/"news" -> pda_tips, "danger" -> pda_alarm, "beep_1"/"beep_2", "welcome", "communication_lost";
  any other key ("no_sound") -> no sound. With timeout > 0 the sound is played later by `CreateTimeEvent`.
- Direct calls without a sender: Quests Rebalance `xr_effects` story messages + `dialogs_lostzone` (pda_task),
  `haru_skills`, ZCP `smr_loot`, `actor_effects` animation toggle, `zzz_player_injuries` HUD key (pda_tips/alarm).

## How the mod works (keep)
- Wrappers installed in `on_game_start` (all modules are loaded before the first `on_game_start`, so load-time
  replacements by other mods are already there): `xr_sound.set_sound_play`, `utils_obj.play_sound`,
  `news_manager.send_task/send_tip/send_treasure`, `dynamic_news_helper.send_tip`.
- news_manager wrappers set `ctx` (category) + `ctx_time = time_global()` around the original call; the xr_sound
  wrapper uses ctx only when `ctx_time == time_global()`, else `THEME_CAT[theme]` (pda_task -> story, beep_1 ->
  news_reports, beep_2 -> news_random, welcome/communication_lost -> news_network, rest -> other).
- NPC messages (`news_npc`): dynamic_news_helper calls with `icon_by == "npc"` (portrait icon; vanilla: task
  gossip, agent rescue, disguise, chimera scan, dialogs_agr_u) whatever the sound key, and news_manager.send_tip with a
  game object as `sender` (tasks_guide guide messages).
- dynamic_news_helper wrapper: known sound key -> call the original with `MARKER` as sound (= no sound), then play
  `play_theme(cat, theme)` when it returned true, delayed by `timeout` seconds (TimeEvents `zzz_pda_notif_sounds`,
  `snd_<n>`, removed on `actor_on_net_destroy`). Playback uses the current master switch and category settings.
  This also skips the sound for news the helper cancelled
  (425's dead-sender check), unlike vanilla which plays it before the icon check.
- "default" at 100 % calls the original function (incl. other mods' replaced .ogg files such as `pda_vibrate`).
  Customized themes also use the stock actor slot and cooldown. A replacement uses a temporary file list with the
  same selection indices, restored even on a Lua error. Volume is applied only to a newly started theme object.
  Customized raw device paths still use their own 2D `sound_object` and skip while the previous one plays.
  Missing files (custom slots) are checked with
  `getFS():exist` once per path, logged once, and fall back to the game's sound.

## Other mods touching the same functions (checked 2026-11-17)
- Replace at load (before us): `425- Dynamic News Manager Fixes and Tweaks` (dynamic_news_helper.send_tip, base GAMMA,
  both profiles), `463- Tasks QoL Pack` (send_task, base), `295- Descriptive Stash Coordinates` (send_treasure(param,
  text), base). All keep the same sound calls.
- Wrap (chain with us in any order): `477- Tasks Guide Spot` (send_tip, base), WearableDevices 0.9.5 `wd_comms`
  (send_tip x2, ignores the sound argument; v31.1 only), PDA Taskboard Redesign (send_task; v31.1 only), DOGMA
  (send_task, temporary send_tip swap, xr_sound; v31.1 only), Animated Campfire Ignition (xr_sound; v31.1 only).
- Known gaps: `perk_based_artefacts` caches `local set_sound_play` at load (artefact cash-back pda_tips is not
  caught). `tasks_defense` / `tasks_pump_station_defense` cache `dynamic_news_helper.send_tip`: their sounds reach
  the xr_sound wrapper without context (beeps keep their news category, pda_tips -> other). Mods that create their
  own `sound_object` are not caught. A sound a mod wraps around ours (e.g. Taskboard's cancel notice) has no context.
- `dynamic_news_manager.script` is replaced (v31.1: `UDE_RUS_4_Standalone_install.1`; G.A.M.M.A:
  `116- Dialogues Expanded`): same sound keys as vanilla, so we classify by the sound key, not by its methods.
- `pda_vibrate` (v31.1 only) replaces 7 PDA .ogg files: "Default" and the built-in choices then play the vibration.
- `dev2` (0.9.6): no change in this area (no new overrides of these scripts).

## Open items
- 1.0.6 (2026-12-09, local build): `vibration_1/2.ogg` = `pda_alarm` / `pda_news` from `pda_vibrate.zip` (Expand's
  pick), 30 % quieter through the X-Ray ogg comment (`base_volume` 0.7; audio data unchanged, so a media player
  plays them at full level). Another author's audio: permission needed before a public release. In-game check pending.
- 1.0.4 (2026-12-09, local build): 9 shipped sounds. In-game check pending.
- 1.0.5 (2026-12-09, local build): `resolve_file` tries `path .. "1"` for game sounds only, never under
  `pda_notif_sounds\` ("Custom 1" played `custom_11.ogg`). In-game check pending.
- Review 2026-12-09, not fixed: a customized raw device path is dropped while the previous one plays; Zone news sounds
  call `orig_set_sound_play`, skipping wrappers installed after ours; MCM defaults duplicate `DEFAULTS`; readmes
  don't say custom files must be 44.1 kHz.
- 1.0.3 (2026-12-05, local build): delayed news reads the master switch when it plays, customized themes use the
  stock actor sound slot and cooldown, and the bilingual Other PDA sounds hint names Barrier and Pump Station
  chatter. Regression scenarios are in `tests.md`. In-game validation pending in MO2 profile `Claude Test`.
- 0.1.0 (2026-11-17): first version (prototype build), with NPC messages category and preview buttons.
- 1.0.0 (2026-11-17): Expand tested 0.1.0 in game ("all fine"); released unchanged as 1.0.0. Public repo
  `expand0501/pda-notification-sounds`, GitHub Release v1.0.0. Discord texts: `docs\discord_en.md`, `docs\discord_ru.md`.
- In-game test list (used for 0.1.0): every category with default 100 % sounds as before; mute and replace for task new/complete
  (take and finish a task), stash (buy coordinates), Zone news (wait for chatter/SOS), NPC message (companion /
  task giver), map discovery, RF receiver; delayed news sound plays with the news; custom slot with and without the
  file (one log line, fallback); volume 50/150; master switch off; "Play sample" in the main menu and in the pause
  menu, with changed but not applied values; MCM test list from skill gamma-mcm; no `[PDANotifSounds]` errors.
- 1.0.1 (2026-11-21, never released alone; shipped with 1.0.2): `revival_muted()` at the top of `play_theme` / `play_path`
  (rawget `aaa_revival_system.pda_muted`, Revival System 0.6.11+, optional): our sound_objects, the delayed Zone news
  sounds and our direct calls of the originals stay silent while Revival hides the news (its own wrappers only
  catch calls that reach them). The MCM preview is not muted (explicit button press).
- Possible next step: per-category hiding of the notification itself (`on_news_received`).
- 2026-11-26: in-game test suite written (`run.ps1 -Suite pns`, plan and scenario list: `tests.md`), tests the installed
  1.0.1 unchanged through upvalues. First run 2026-11-26 (run automatically, not "tested by Expand"; profile `Claude Test`,
  save `claude_test`, installed 1.0.1): `reports\autotest-20261126-204616.txt` (basics) + `-204742.txt` (all 12): 11 PASS,
  `live` FAIL = runner bug (**verified**: in pass mode the mod calls the original, whose own `sound_object` the runner counted;
  the mod's code returns before `play_file`, so no double sound). Runner fixed (counts only sound objects created by the
  mod's functions); `basics` needed `get_sound_choices` as an upvalue root. No mod bug found. Rerun `live` to confirm.
- 1.0.2 (2026-11-26, Expand confirmed tested in game 2026-11-26; pushed, tag v1.0.2): custom slots 4 -> 15 (Expand, 2026-11-26): `SOUND_CHOICES`
  `custom_1..15`, eng/rus `ui_mcm_lst_pdans_custom_N`, "1-15" in MCM info/hint, readmes, README.md, Discord texts. The
  test runner copy (`CUSTOM_SLOTS = 15`) matches it, so `basics` fails against the installed 1.0.1 until the new build
  is installed. Per-path `getFS():exist` check is lazy (first use), so more slots cost nothing at load.
