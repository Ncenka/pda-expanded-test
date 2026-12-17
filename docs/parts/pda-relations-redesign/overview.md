# PDA Relations Redesign

Goal: make the PDA "Relations" tab readable at a glance (mockup approved by Expand, 2026-12-16).

## Decisions

- Muted text colours, stock grey PDA grid lines, no filled blocks or gold borders (Expand, 2026-12-16). **fixed**
- The view button shows the current mode as its text ("View: symbols" / "View: numbers"). The mode is not saved.
- No MCM options. Layout and colours are **fixed** (script constants, `xpr_pda_relations.xml`).
- Own row: state = community relation of the faction to the player's community plus reputation; number = reputation.
- Matrix: the upper half is dimmed only where both directions are equal.
- Faction patches by texture id `ui_mm_faction_<community>` (GAMMA UI, or GRIP's larger ones). HD Inventory Icons
  Framework support is not needed: it handles item icons only.
- Only `ui_pda_relations_tab.get_ui` is replaced; the stock companion `autoupdate` is reused.

## Dependencies and conflicts

- Needs `ui_mm_faction_patches` (base GAMMA). No mods to disable.
- Dynamic Aspect Ratio Tweaks (disabled in Claude Test and G.A.M.M.A) also patches this tab: not supported.

## Related installed mods

- G.A.M.M.A. UI / Kos' GRIP v1.6: the faction patch atlas.
- GAMMA `modxml_portrait_cover.script`: patches the stock tab's `Reset`; repeated in `update_companions`.
- fatal-error PDA monkeypatch: calls `get_ui()`, unaffected.

## Open items

- Not tested in game: layout, text widths (Russian and English), hover, companions, other player factions.
