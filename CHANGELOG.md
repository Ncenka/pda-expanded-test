# Changelog

## 2.7.5

Tested in game (Expand, 2026-12-19).

- Installer: the "Icon frames" picture is a current game screenshot with the HD portraits and task pictures.
- PDA Notes: the edit box of a new note no longer disappears after the first typed letter; a "%" in a note no longer breaks the reading view.
- Waypoint and Map Pins: a pin's name label is dropped with its object (it could be used after the engine freed it); "wipe all" removes only our own map spots and does nothing before the saved pins are loaded; pins whose object id now belongs to another object are removed; the pin menu works again after a language change.
- Quest item pictures: a repeated corpse quest no longer shows the previous item's picture.
- Contacts and Fatal Error: a PDA that cannot turn in tasks (tier limit) cannot turn them in from Contacts either, and says so.
- Statistic: a later PDA that reuses an object id is counted again.

## 2.7.4

Not tested in game.

- HD Map source folders merged: `70 HD Map` (all maps, Meadow of GAMMA included) and `71 HD Map Redux X Meadow` (the Meadow map laid over it). The installer offers the same choices as in 2.7.3.
- HD Map: all maps, the global map and the Redux × Meadow map included, are slightly less grainy and sharp; worn roads, concrete, cracks and overgrowth stay. The zoomed-out map is calmer, because the files now have mip levels. The maps use about a third more video memory for that.
- Installer: new pictures for HD Map and Redux × Meadow HD Map, made from the new maps.

## 2.7.3

Not tested in game.

- Installer, HD Map: only two choices are left. "HD Map" (the sharp maps with clouds; with it off the mod does not touch the maps) and, on the next page, the checkbox "Redux × Meadow HD Map". The checkbox is shown only after HD Map is picked and can be ticked only while the mod "Redux X Meadow" is installed and enabled in MO2 (checked by its file `gamedata\scripts\zzzzz_for_level_add_redux.script`). It replaces the Meadow map of GAMMA.
- Removed: default resolution maps, "without clouds", the "None" choice and the Meadow group (folders 70, 72, 73, 75, 76, 77) and their installer pictures. New picture for HD Map.

## 2.7.2

Not tested in game.

- Installer: new pictures for Better Contacts, Better Tasklist, Better Taskboard, Expanded Notification Sounds and Map Zoom; Icon frames show their frames picture again.
- Installer: credits in the option text and in MCM: ONLYTILT (PDA My Tasks2), 1xaxa (PDA Taskboard Redesign), qqq (co-author of the statistic window), Invertlook (HD Map), CatsPaw (Personal Adjustable Waypoint).
- Waypoint and Map Pins is now called "Simplified Personal Adjustable Waypoints" (installer, MCM page, readme); its text says it is a lighter version of CatsPaw's mod. It has no installer picture.
- Portraits of far away quest givers and Larger message portraits are always installed, the installer options are gone (both are set in MCM: "offline portraits" switch and the portrait size).
- Installer: the Redux X Meadow choice is renamed to GAMMA + mod "Redux X Meadow" (enable ONLY with "RxM" mod).

## 2.7.1

Not tested in game.

- Installer: every option has one game screenshot; the extra "more pictures" entries of 2.7.0 are removed (a FOMOD option can show one picture only).

## 2.7.0

Not tested in game.

- Waypoint and Map Pins reworked: a pin has an optional name (shown above the pin on the map), an optional description (shown as the hover hint only when you wrote one) and one of ten icons. Setting, moving and cancelling the waypoint work as before. The coloured pin sets, locks, body marks, NPC and patch icons, sidebar and stash conversion are gone, so three large textures (`paw_hud_assets.dds`, `ui_icons_paw_body_marks.dds`, `mcm_screenpos_preview.dds`) are no longer shipped.
- Waypoint and Map Pins, MCM: every icon has its own on/off switch. The icon used last is the default of the next pin. Old pins whose icon is gone show the red pin.
- PDA Notes: the text of a note is shown as wrapped text; the "Edit text" button switches to the edit box, "Read view" switches back. An empty note opens in the edit box.
- Installer: the pictures of the options are real game screenshots (several per option where useful).

## 2.6.3

Not tested in game.

- Better Tasklist: with Immersive Tasks (0.1.1 or newer) installed, a task's card also shows what you know about the target or the place: name, faction, map and, in Hardcore, when it was last seen.

## 2.6.2

Not tested in game.

- HD pictures: the compass of storyline tasks is redone as a worn field compass, darker and closer to the game's own picture.
- Better Taskboard: an offer without a picture of its own, such as "Recover Sidorovich's Shipment" before you take it, shows this compass instead of the game's tiny blurry one. The shipment's own picture comes once the task is taken, because only then the quest picks the item.

## 2.6.1

Not tested in game.

- Quest item pictures: the items of the four corpse quests (two shipments of Sidorovich, Petrenko's and Sakharov's) have a picture. Before, these quests kept the quest's own picture.
- Quest item pictures: the guitar, harmonica, hand watch and both night-vision headlamps (1PN93-1, PN21KL) are redone.

## 2.6.0

Not tested in game.

- Expanded PDA Statistic: PDAs are counted when you pick them up (once per item), not when you hand them to a trader, so PDAs you take apart count too. The list shows them by type (common, uncommon, rare); the old by-faction delivery counts stay in a separate section of saves that have them.
- Expanded PDA Statistic, Money: new line "Other bonuses" for money other mods or the game pay to you outside trading, task rewards, finds and PDA hacking (for example mods that buy items for money).

## 2.5.11

Not tested in game.

- Quest item pictures: new pictures of models we built ourselves, for fetch quests that asked for a guitar, a harmonica, a hand watch and the two night-vision headlamps (1PN93-1, PN21KL). The game's own models of these did not render well.

## 2.5.10

Not tested in game.

- Quest item pictures: the guitar and harmonica pictures of 2.5.9 are removed (the renders were wrong). Those quests show the quest's own picture again. The PDA and Leatherman pictures stay.

## 2.5.9

Not tested in game.

- Quest item pictures: five more items asked for by fetch quests have a picture: PDA (common and uncommon, the PDA picture of the rare one), Leatherman, guitar and harmonica. They are the game's own models, so the harmonica is as dark as in the game.

## 2.5.8

Not tested in game.

- Quest item pictures: the corpse quests ("Recover <trader>'s Shipment") show the picture of the item the quest put on the corpse, in the taskboard and the quest messages. Before, they kept the quest's own picture (the compass). An item without a picture of ours keeps the quest's own picture.

## 2.5.7

Not tested in game.

- Better Taskboard: a task card could show the picture, title and text of another task. Each card took the details of the n-th message sent while the board was prepared, so one task that sent no message (for example a mutant hunt whose squad was already gone) moved every later card by one.
- Lower PDA key: new MCM option "block other mods' keys while lowering" (on). Off: keys other mods send in answer to our reload press are no longer dropped.
- Lower PDA key: if releasing the key fails, the game's key handler is still put back.
- Better Taskboard: the labels of delivery tasks (name, faction, location, item) were Russian in every language and garbled; now English and Russian texts.
- Better Taskboard: a failed refresh with async refresh off no longer leaves the board's NPC as the "talking" person, which could make real dialogs and trade act on the wrong NPC.
- PDA receiver: +1 and +10 turn it on from Off (at least at the lowest frequency); before, they did nothing. With a radio mod other than New Extensible RF Sources the PDA-only mode no longer replaces its sounds.

## 2.5.6

Not tested in game.

- Contacts: the "Show on map" marker has a map spot of its own. Before, it used the game's VIP spot and could remove a story character's VIP marker or be removed by it.
- Lower PDA key: the diagnostic log lines are gone. The cause of the Escape is known: MCM Keybind Overview's shortcut was on the same key as the game's reload (F10). PDA Expanded keeps blocking it; move that shortcut to a free key if F10 is your reload.
- Better Tasklist: no false error line and no extra work in the taskboard when our Better Taskboard is installed next to the standalone Custom iTheon's PDA Taskboard Gamma.
- Errors raised inside a task's reward effects now show the line that failed in the log.

## 2.5.5

Not tested in game.

- "Item lost" notifications show the icon of the item you gave away, like "Item received".

## 2.5.4

Automated run of the Contacts and Tasklist scenarios passed (15 of 15); the other changes below are not tested in game.

- Changing the game language while playing no longer leaves the old language in the Better Tasklist window, its map button, Contacts, Statistics, Relations and the RF receiver. No restart needed.
- Better Tasklist: the leftover decoration above the scroll bar is gone.
- Map tab: the map begins a little lower and no longer touches the filter buttons above it. Its bottom edge stays.
- RF receiver: "Back to Launcher" is at the top right, where the Artefact Almanac has its "Back" button.
- MCM, General: "Notification frame shape", cut corner (default, as before) or rectangle.
- Better Taskboard: the "Cancel tasks" section is gone. Tasks are cancelled in Better Tasklist, Better Contacts or in person.
- Contacts: the NPC now answers "Where do I find you?" (sends the location, then "Check location" opens the map centred on them) and "I'm coming". Three phrases each for every faction and traders, in both languages.

## 2.5.3

Not tested in game.

- Notification icons have their bevelled bottom-right corner back, as before 2.5.0. Contacts portraits keep the plain frame.

## 2.5.2

Not tested in game.

- Contacts: phrases rewritten by Expand (Russian), the English ones follow them.

## 2.5.1

Not tested in game.

- PDA notifications show their pictures whole. The engine cut a quarter of the width off at the sides on a 16:9 screen (the scales' pans, for example).
- The scales picture is the one of 2.4.0 again; the redrawn one of 2.5.0 is gone.

## 2.5.0

Not tested in game.

- Key that lowers the 3D PDA: the log of 2.4.0 showed that some mod answers the PDA key with an Escape press, which put the PDA away. That Escape is now dropped; the log (`[PDAX]`) names its sender. To reproduce: bind a key in MCM (F6), raise the 3D PDA, press it.
- Contacts: when you cancel a task, the NPC asks "You mean ...?" instead of saying only the task's name.
- Contacts: the radius in which people nearby are found is an MCM option, 20-300 m (default 68, as before).
- Contacts: a long name no longer runs over the task count in the list, or into the text of a conversation.
- No dark panel behind the tab buttons any more (map, tasks, statistics, relations, encyclopedia, messages, radio, warfare).
- Notification icons and Contacts portraits have a plain rectangular frame. Its cut corner was painted in the colour of the PDA's panels and showed as a dark triangle.
- New "supporter of balance" picture (reputation messages): the whole pair of scales; the old one showed only the lower half.
- MCM: Better Tasklist and Better Contacts have pages of their own; "text fit" is a section of the Better Taskboard page. Saved settings are kept.
- Active Task UI Enhancements: its task counter is placed left of our info line on the map tab instead of over the tab buttons, unless you moved it yourself. Switch it on in that mod's MCM.
- All phrases of the Contacts conversations are in one text file, `tools/contacts/phrases.txt`.

## 2.4.0

Not tested in game.

- Installer: Better Tasklist and Better Contacts are two options now, both on by default, and each works without the other. Without Better Contacts the tasklist's "Turn in" and "Cancel" act at once; without Better Tasklist "Show on map" of the Contacts tab opens the game's own map. Their shared task rules, reward message and MCM page (now "Better Tasklist and Contacts") come with either.
- PDA notification "Item received": shows the icon of that item over the dimmed game picture. Not for messages inside a dialog.
- The sniper task picture is black and white and has no reticle painted in. With the "Kill target crosshair" option the reticle is drawn over it, as over kill targets, on taskboard cards, in PDA notifications and in the Better Tasklist, and follows the MCM switch and opacity. Not in the PDA message history.
- Contacts: button captions were off centre and backgrounds had the wrong width ("Show on map", "Pin", "Remove", "Close", task buttons).

## 2.3.0

Not tested in game.

- HD Map: new maps (HD-Map 0.2.4). The installer offers: no map, default or upscaled resolution, Meadow of GAMMA or of Redux X Meadow, with or without clouds. They replace the maps of 2.2.x and the Sharp / Light choice of the global map.

## 2.2.1

Not tested in game.

- Contacts: the restock time shows only for traders, mechanics, medics, leaders and other unique characters, not for ordinary stalkers.
- Contacts: the selected person is highlighted more clearly in the list.

## 2.2.0

Run automatically (2026-12-17, suite `pdaxct`, runs 20261217-062603 and 20261217-063842): all 9 scenarios pass. Not tested by hand.

- New Contacts tab (part of Better Tasklist): givers of your tasks, people you talked to and people nearby, with role, place, reputation, restock time, "Show on map", pin and remove. Ordinary stalkers are forgotten after 7 days unless pinned.
- Tasks are turned in and cancelled in a conversation on that tab, with the lines of the talk in person. The tasklist buttons open it. Warfare keeps the direct buttons, because its own tab replaces Contacts.
- Storyline tasks, and item tasks while "turn in item tasks" is off in MCM: the NPC asks you to come in person. The lines depend on the NPC's and the player's faction.
- Every ready task has a "Turn in" button in the tasklist now.

## 2.1.6

Not tested in game.

- HD pictures: the compass of storyline tasks (`ui_iconsTotal_storyline`) is our own picture now; it was the game's 83x47 one. Better Tasklist also uses it for tasks without a picture, in place of the Compass artefact.
- Quest pictures: the hunted chimera stands upright with both heads in view.
- Test build for the key that lowers the 3D PDA: with some setups it puts the PDA away instead. After the key press the log gets the PDA's state and all key events for 2 seconds (`[PDAX]`). To reproduce: raise the 3D PDA, press R, then close the game and send the log.

## 2.1.5

Not tested in game.

- Better Tasklist: some tasks have no giver in the game's data. For such tasks taken from now on, the NPC you are talking to when you get the task is shown as the giver. Display only: turn-in and rewards are unchanged.
- Better Tasklist: a portrait of a hooded stalker with a question mark in place of the face, in the style of the other portraits, replaces the gray noise when the giver is unknown.

## 2.1.4

Not tested in game.

- A key of our own lowers the raised 3D PDA (MCM, R by default), on every tab. It replaces the aim key of 2.1.3, which right clicks got in the way of. For setups where a mod owns R and the game's reload action is on another key.
- HD Map: level maps are the clean upscale of 2.0.1 again, without the abandoned look of 2.0.2 and 2.0.3.

## 2.1.3

Not tested in game.

- Crash without a log when Esc or the PDA key was pressed with the 3D PDA raised: those keys are no longer changed and put the PDA away at once, as in the unmodded game. Cause not proven:
  2.1.2 pressed the reload key from inside the key event. To test again: raise the 3D PDA, press Esc; raise it, press the PDA key.
- The aim key now lowers a raised 3D PDA, and raises it again as before. Not on the map tab, where the right click opens the map menu. The reload key must be bound. New MCM switch instead of the Esc one.
- MCM: one entry, PDA Expanded, with a page for every installed part. Saved settings are taken over.
- Relations: the legend is next to the header, "Show numbers" is at the right edge with its checkbox after the text.

## 2.1.2

Not tested in game.

- Icon frames (part 4) also on the pictures of the PDA message history (Messages tab), with the option "Frames on contacts, articles and messages".
- Better Tasklist shows the quest item and mutant pictures (part 2) instead of the task's stock picture. A task without a picture shows the full-size compass instead of the game's tiny
  default one.
- The PDA key lowers a 3D PDA first, like Esc. Each such press with the PDA up logs its state (`[PDAX]`).
- Relations: the view button is now a "Show numbers" checkbox; the auto-update label of the companions is no longer cut off.

## 2.1.1

Not tested in game.

- Installer and readmes now say what the Waypoint and Map Pins part leaves out, including fast travel to new pins, and list its MCM page. No game files changed apart from version numbers.

## 2.1.0

Not tested in game.

- New part: PDA Relations Redesign (from 0.1.0), a clearer Relations tab.
- New part: Waypoint and Map Pins (from 0.1.2), a cut-down Personal Adjustable Waypoint by Catspaw. Disable mod 330 with it.

## 2.0.3

Not tested in game.

- HD Map: the abandoned look of roads and concrete is half as strong.

## 2.0.2

Not tested in game.

- HD Map: roads and concrete on the level maps look abandoned: dirt, cracks, ragged edges and plants growing through. The global map is unchanged.

## 2.0.1

Not tested in game.

- HD Map: all level maps and the global map are rebuilt from GAMMA's maps (real ground texture), AI upscaled, in the colours and with the clouds of IL BetterMaps Grey. Limansk and Pripyat (l11) are twice as large as before. The Redux X Meadow map is redone from its 2048 source.
- HD Map: the global map comes in two sizes, Sharp 8192x16384 (default) and Light 4096x8192.
- PDA: the first Esc lowers the 3D PDA so you can walk, the second puts it away. MCM option "Esc lowers the PDA first", on by default.
- Relations tab: the text next to the button is gone.
- PDA Notes: launcher icon in the grey of the other icons; opacity slider (also in MCM); no X, "Press Esc to close" in its place.
- RF receiver: the PDA has it only with an app launcher (Fatal Error, Mod App Creator). It no longer replaces the Radio tab, and a receiver left on in an old save stays off without the launcher.
- Black and white kill targets are part of Better Taskboard; the MCM option is removed.
- Installer: launcher icon fixes install by themselves, scanlines are on by default, clearer texts for HD Map, Fatal Error and Living Devices.

## 2.0.0

HD PDA Icons Overhaul is now PDA Expanded. Not tested in game.

- Merged: PDA My Tasks2 (Better Tasklist), PDA Taskboard Redesign 1.3-test and Taskboard Redesign Fixes 0.1.0 (Better Taskboard), SoC style PDA statistic window 1.1.5 (Expanded PDA Statistic), PDA Notes 0.1.0, PDA Notification Sounds 1.0.6 (Expanded Notification Sounds), Advanced map scale in the PDA (Map Zoom), IL BetterMaps Grey 1.0 and Meadow Grey PDA Map 0.1.0 (HD Map), Fatal Error Patches and Improvements 1.0.9.
- Better Tasklist: a task turned in from the PDA shows one money message with the reward and the item compensation together, rounded up to 50.
- Better Tasklist: the My Tasks turn-in patch is built in. The Task List button works with Fatal Error without replacing its script.
- Map Zoom: the limit is an MCM option (6 to 30, default 27), works after a game restart.
- Better Taskboard: two missing Russian strings.
- Installer: language page, one page per part, pictures and descriptions for every option.

## 1.0.5

- Icon frames (part 4) also on the task cards of PDA My Tasks: NPC frame on the giver portrait, task frame on the picture (follows MCM "Frames on task cards"). A giver that is a squad (My Tasks shows noise and "unknown") gets the portrait and name of its first member (follows "Offline portraits fix"). Does nothing without PDA My Tasks. Not tested in game.

## 1.0.4

- Larger message portraits: the picture box now keeps the shape of the 83x47 news pictures at any resolution, so changing the size scales the picture instead of cropping it (the engine crops a picture to its box). The slider now goes from 0.5 (smaller than the original) to 3.

## 1.0.3

- Icon frames (part 4) also on the Statistics tab of SoC style PDA: the leaderboard portraits get the NPC frame, the achievement pictures the notched ring. Follows the MCM option "Frames on contacts and articles". Needs SoC style PDA (the engine's own Statistics tab stays unframed).
- Not framed: message-history pictures (built by the engine, no way to attach a frame).

## 1.0.2

- Icon frames (part 4) also on the portraits of the PDA Contacts tab and on the Encyclopedia pictures: a double line, and notches at two opposite corners on achievement articles. New MCM option "Frames on contacts and articles".
- Not framed: leaderboard, achievements and message-history pictures (built by the engine, no way to attach a frame).

## 1.0.1

- 23 pictures of the HD pictures and Scanline style sheets redrawn after player notes.

## 1.0.0

- First public release. Same content as 0.8.2.

## 0.8.2

- Sniper picture of kill quests: a hooded stalker with a masked mouth, standing without a weapon.

## 0.8.1

- New sniper picture for kill quests: a clean render of a stalker aiming, in place of the damaged old picture.

## 0.8.0

- New installer option "Scanlines and softer colours" for the mod's icons, task and quest item pictures (off by default).
- The sniper picture of kill quests has the same crosshair as real targets: same place, same thickness.

## 0.7.10

- Much less wear on the duct tape, the grease jar and the sausage.

## 0.7.9

- Less wear on the caffeine box, duct tape, grease jar, stimpack, Rusak gun oil, sausage casing, the three sewing kits and the solvent bottle.
- New smooth anti-rad capsules in clear blister pockets.

## 0.7.8

- Blood on mutant hides is darker, like dried blood; on faction patches a little darker.
- Tea and mineral water are larger; antibiotic, anti-rad, cigar, antidote, jar and joint pictures are smaller.
- New models: cyan tablet strip, fracture hand and lurker tail. The sewing kit has more detail.
- Sausage has a textured casing, the battery has a Russian label, the marijuana bag has no blood.
- More wear on several items that looked new; less on the tobacco box, injector and sleeping bag.

## 0.7.7

- Faction patches and mutant hides have a little blood and dust.
- Weapons and several items show light wear; the metal magazines are more worn.
- Upgrade kits no longer have the yellow tier arrows.
- New models: sleeping pills, chlortetracycline blister, joint (unlit), marijuana (a bag of buds), mirror.
- PDAs have a working screen; bandage and gun oils are smoother; beer glass is darker and shinier; the expert toolkit is bigger.
- The chimera hunt picture is new and crouches.

## 0.7.6

- Mutant hides (all but boar and chimera) are new: flat furred or leathery pelts made from each mutant's own skin.
- The cat mutant stands upright instead of lunging.

## 0.7.5

- Cleaning kits are laid out like their inventory icons: open tins, a deep tool box with a handle and a canvas ramrod case. Much less wear, no rust stains.

## 0.7.4

- Cleaning kits look used: dirt, rust, scratches, stained patches and rags, worn labels, spare rods and instructions in the lid.

## 0.7.3

- Cleaning kits and the ramrod set are open cases and a pouch with solid rods, brushes, oil and patches.
- The flashlight has a reflector, a bulb and a glossy glass lens.
- Pills sit in clear plastic blister pockets; the radioprotector strip is smaller.

## 0.7.2

- The cooking kit is shown as a portable gas stove.
- The poltergeist picture has no body: lightning and lifted things in a dark room.

## 0.7.1

- Quest item pictures: many item pictures redone: bottles and cans stand, small kits are larger and laid across the picture, no more
  ground or asphalt under items.
- New models for pills, the injector, sewing kit, sleeping bag, tape, canteen, steel wool, bread, cards and the cat thyroid.
- Mutant hides are thick folded pelts; lurker and psysucker hides have their own pictures.
- The poltergeist is shown as a creature, like the other mutants.

## 0.7.0

- Quest item pictures: medicine, food, junk, backpacks and the rest of the requestable items have pictures now.
- Item pictures redone: many more surfaces and lights, soft backgrounds, sharper models.
- Mutant hides are shown as real pelts.

## 0.6.0

- Quest item pictures: many more "bring item" quests show the requested item: all mutant parts and hides,
  drinks and smokes, repair supplies and kits, devices, tools and upgrade kits (chevrons show the kit tier).

## 0.5.1

- NPC portraits fix is on by default.
- Corrected its requirement: only Dux's Innemurable Characters Kit, not Better Portraits Icons.

## 0.5.0

- New installer option, off by default: NPC portraits fix (from NPC Portraits Fix 1.0.0).

## 0.4.0

- MCM settings for every installed part except the HD pictures: on/off switches, frame brightness, crosshair
  opacity and message portrait size.

## 0.3.0

- New installer option: larger NPC portraits in HUD PDA messages (from PDA Message Portrait Size), size slider in
  MCM (1-3, default 2).

## 0.2.0

- The kill target crosshair is its own installer option (it was part of the quest item pictures).
- Demo pictures in the installer for quest item pictures, icon frames, black-and-white targets and the crosshair.

## 0.1.0

- First version: HD PDA Notification Icons 1.2.4, Quest Item Pictures 0.3.1, Taskboard Redesign Icon Frames 0.5.0
  and Taskboard Redesign Offline Portraits 0.2.0 merged into one mod with installer options.
- Painted picture style only (the Clean style is not included).
- No MCM menu: parts are chosen in the installer; frame brightness is fixed at 140.
- Icon frames and black-and-white kill targets are separate options.
