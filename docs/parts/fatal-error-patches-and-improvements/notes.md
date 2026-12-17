# Fatal Error Patches and Improvements: design details and technical notes

Moved from `CLAUDE.md` on 2026-12-08. Read only the section the task needs; the current state stays in `CLAUDE.md`.

## 1.0.4 Non-HD icon resolution option

Adds Icon resolution (HD Icons Framework (100 px) default vs Standard / Non-HD (50 px))
to Step 1 of the FOMOD installer. Non-HD pairs downscaled 512x64 (1x1) and 1024x64 (2x1)
DDS atlases (12..15) with inv_grid_scale = 1 configs (16, 17) so the eight playable
PDAs use 50x50 / 100x50 crops (device_pda_new at x=7 in 1x1 and x=14 in 2x1;
itm_pda_uncommon at x=8 in 1x1 and x=16 in 2x1).

In-game check: install the Non-HD option without HD Inventory Icons Framework enabled (both
1x1 and 2x1, with/without tiers) and verify all eight playable PDAs and itm_pda_uncommon
render full unclipped icons in inventory, trade, and spawner.

## 1.0.3 Milspec PDA MCM names

Adds an optional FOMOD checkbox (Recommended, under PDA names in Step 1) that
ships zzz_st_expand_fe_milpda_names.xml in eng and rus to rename all
eight Milspec PDA MCM submenus (ui_mcm_menu_cfg_device_pda_*) and their
visibility toggle labels (ui_mcm_milpda_cfg_device_pda_*_enabled) to Fatal
Error's model names without the PDA /КПК  prefix. The zzz_ filename loads
after both catsy_milpda.xml and Fatal Error's st_fe_mcm.xml.

In-game check: open MCM -> Milspec PDA in English and Russian and verify all
eight PDA submenus and top checkboxes show the model names (with no missing
strings or version-number leftovers).

## 1.0.1 remote task turn-in

In `v34 - fatal error mod setup`, complete an eligible non-story task with
PDA My Tasks2 enabled. Open Area Map and Task List with the h1930 or GETAC
and check that Turn in is absent. Equip the h1945 or a higher-tier PDA and
check that Turn in appears and awards the normal reward. Check a second
task through the usual NPC dialog on a tier 1 PDA.

## 0.1.20 Almanac and RF app access

Both apps require Fatal Error tier 2 or higher in slot 8. Check the h1930
and GETAC (tier 1), the h1945 (tier 2), and a higher-tier model in
`v34 - fatal error mod setup`. Test launcher visibility after swapping
PDAs, Almanac's optional PDA tab and flat hotkey, and RF Back to Launcher.
With the grey icon option enabled, compare Almanac against BIOS and Database
at both launcher icon sizes.

## 0.1.16 RF receiver app

In `v34 - fatal error mod setup`, enable Fatal Error and PDA My Tasks2 and
select the PDA My Tasks compatibility checkbox. Open Launcher on Fatal
Error's HP iPAQ h1945 Pocket PC (`device_pda_1`), open the RF receiver,
then press Back to Launcher. Repeat after loading a save and check that the
standalone RF receiver still tunes.

## 0.1.15 optional PDA My Tasks compatibility

The unchecked FOMOD option supplies a patched copy of Ncenka's Fatal Error
1.7.9.6 PDA dispatch script. The normal map delegates to the previous PDA
handler. Keep the Fatal Error checks and alternate screens when rebasing.

In `v34 - fatal error mod setup`, enable Fatal Error and PDA My Tasks2.
Open Area Map with normal signal, open Task List, return to the map, and
repeat after reloading. Check the no-signal screen in an affected area.

## 0.1.14 optional Advantech zoom fix

The unchecked FOMOD option restores Fatal Error's GAMMA aim offsets for
`device_pda_milspec_hud` (Advantech P37B) after the New PDA 3D Models config.
In `v34 - fatal error mod setup`, equip the Advantech and zoom in to check
that the bottom of the screen is visible.

## 0.1.13 shared layout configs

FOMOD size choices install shared DLTX files and explain the matching
Fatal Error atlas requirement. Badge choices only affect the selected DDS.
Validate that all eight option combinations install the same files as 0.1.12.

## 0.1.12 playable PDA icons only

Only the eight playable `device_pda_*` models use redesigned art. Looted
and Senya's quest PDAs retain the original Fatal Error icon crops. GRIP's
three direct looted PDA overrides still take priority. The uncommon loot
fallback copies its original sprite at double pixel density to match GRIP's
inherited scale. The damaged quest Kulon inherits its crop from the intact one.

In-game check in `v34 - fatal error mod setup`: open Items (Device) in the
debug spawner and compare the eight playable icons with the looted row.
Check the quest variants by section and repeat with the 2x1 FE layout.

## 0.1.10 thinner star outlines

Thin the black outline on the GETAC and Advantech stars in both layouts.
Keep the Advantech chevron and the other tier badges as shipped in 0.1.9.

## 0.1.9 high-resolution installer previews

All five previews are 1920 px wide. Use the original PDA renders and badge
sources for the enlarged previews. The game still uses the packaged DDS files.

## 0.1.8 installer previews

Each FOMOD option shows a PNG preview. Icon previews use crops from the DDS
payloads. The name preview shows the three previous and replacement titles.

## 0.1.7 optional model names

Use model names is an unchecked FOMOD option for any icon combination.
Its DLTX and string tables match Fatal Error PDA Names 0.1.0. Test the
checkbox with the standalone naming patch disabled.

## 0.1.6 FOMOD

One MO2 installer offers two independent choices for tier badges and grid
size. The four numbered payloads match the plain 0.1.5 and tier 0.1.3 builds.
Tier badges with 1x1 icons are the recommended selections. Validate all
four installer paths against their original DDS and DLTX files.

## 0.1.5 textured MilDEF

The MilDEF uses the Fatal Error HUD mesh and the `item_pda2_black.dds` and
`item_pda2_label.dds` textures from `F:\Anomaly\db\textures\textures.db1`.
Only the baked icon atlas ships with the patch. The remaining renders and
the two layout configs follow 0.1.4.

## 0.1.4 rendered artwork

Matches the chosen preview based on the Fatal Error meshes. The MilDEF
uses GRIP's military PDA crop, with the old red chevrons isolated and
removed. The remaining setup follows 0.1.3.

## 0.1.3 cleaned artwork

Uses 100 pixels per logical cell with `inv_grid_scale = 2`. Requires Fatal
Error and HD Inventory Icons Framework. Root gamedata is 1x1 and the 2x1
folder is the alternate MO2 data directory. The tier variant shares the same
layout configs and differs in badge pixels. Check the spawner, inventory,
crafting and trade in `v34 - fatal error mod setup` after a restart. Check
both layouts and verify the looted PDA sections use their model's artwork.

## 0.1.2 original artwork

Standalone patch for Ncenka's Fatal Error 1.7.9.6, with either the 1x1 or
2x1 installer icon option. GRIP's later DLTX config previously overrode the
textures, crops, and scale of several Fatal Error PDAs. The patch includes the
selected Fatal Error PDA icon config again after that override and sets the
matching scale to 1 (fixed DLTX value). The three looted PDAs need an explicit
texture because Fatal Error's original options rely on parent inheritance,
while GRIP adds a texture directly to each looted section. The 2x1 include
also reapplies Fatal Error's detector artwork from the same option.

In-game check: with the patch enabled after Fatal Error, restart, open New Game
and compare PDA (Version 0.1) with a matchbox. In 1x1, the icon uses one full
cell and is comparable in size. In 2x1, the horizontal icon is two cells wide
and one cell tall. Repeat for the MilDEF DB6M and MT-55 Kulon in the debug
spawner and inventory. Verify the HP iPAQ at Petrenko, PDA 1/2/3 in the
Devices crafting category, and a looted PDA use Fatal Error artwork at the
selected size. The `v34 - fatal error mod setup` screenshot confirmed the
HP iPAQ uses Fatal Error's name and GRIP's old art. In-game verification of
0.1.2 is pending.
