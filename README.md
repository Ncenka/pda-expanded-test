# Better Contacts

Standalone source module for the **Contacts** tab in the S.T.A.L.K.E.R. Anomaly PDA.

## Contents

The module is located in `src/11 Better Contacts`. Install its `gamedata` directory as an MO2 mod.

This repository contains the Contacts tab, its custom PDA-dialogue API, localization, UI resources and the support scripts needed to keep task contacts and remote task turn-in working. The support scripts were moved into this module from the former Task Rules part so that Contacts does not require another module from this repository.

## Custom PDA dialogues

Create a dialogue from another Lua script:

```lua
local dialog_id = pdax_dialog.create_dialog(
    "ui\\ui_noise",
    "We need to discuss something.",
    {
        function(talk, id)
            printf("The first answer was selected: %s", id)
        end,
        function()
            printf("The second answer was selected")
        end
    },
    {
        "st_my_dialog_accept",
        "st_my_dialog_decline"
    },
    100
)
```

The answer functions are called when the player selects the corresponding localized answer. The returned ID can be passed to `pdax_dialog.remove_dialog(dialog_id)`. Custom dialogues are runtime-only: register them again after a save is loaded.

## Notes

- The Contacts tab is unavailable in Warfare and on PDA models that do not provide the Contacts tab.
- The built-in task conversation rules remain in place. Some tasks must still be handed in in person.
- The nearby-contact radius is configurable through the Contacts MCM page.
- The map integration uses the game's map when the separate Better Tasklist map tab is not installed.

The source is based on **PDA Expanded by Expand**. See [LICENSE](LICENSE) for the applicable license and attribution.
