# PDA Notes

Goal: the player writes their own notes, in sections, in an ImGui window opened by hotkey, and reads them in the PDA.

## Decisions (Expand, 2026-12-16)

- Notes are **per save game** (fixed; `m_data.expand_pda_notes`, version 1), stored as UTF-8.
- Encyclopedia category "My notes": shows each note as text, with an **Edit** button that opens the window.
- PDA frame is **drawn** with ImGui colours and shapes (Lua can't draw textures).
- MCM: hotkey (Home), launcher app (on), encyclopedia category (on), pause while open (off).
- Fixed (script constants): name 128 bytes, note 8192 bytes (InputText sizes in `expand_pda_notes.script`).
- Only Esc closes the window: Lua can only open the overlay (console `rs_editor`), never close it.

## Files

- `expand_pda_notes.script` (data, window), `zz_expand_pda_notes_pda.script` (encyclopedia, MAC app),
  `expand_pda_notes_mcm.script`; `tools\make_strings.py` (both string tables), `tools\make_icon.py` (app icon).

## Dependencies and conflicts

- No required mods. MAC app only when `mac_mcm` exists (Fatal Error; not in base GAMMA 0.9.5.1).

## Related installed mods

- Sleeping Ironman: ships the winning `ui_pda_encyclopedia_tab.script`.
- G.A.M.M.A. Arti Recipes Overhaul: patches `InitArticles` / `InitCategories` (`ui_pda_autoinject.script`).
- Arrival 1.0: patches `InitArticles` (`drx_da_main.script`).
- Fatal_Error_Patches_and_Improvements_by_Expand: winning `mac_mcm.script`.

## Open items

- Not tested in game yet.
- Engine risk (read from source, untested): `os_clipboard::paste_from_clipboard` gets a null buffer on Ctrl+V in any
  ImGui field (`imgui_base_input.cpp`, `GetClipboardTextFn`). Readmes say not to paste.
- Unverified in game: ImGui draw order over PDA/inventory, default hotkey conflicts, encyclopedia button position.
