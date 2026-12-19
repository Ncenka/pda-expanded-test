# Better Contacts

Standalone source module for the **Contacts** tab in the S.T.A.L.K.E.R. Anomaly PDA.

## Contents

The module is located in `src/11 Better Contacts`. Install its `gamedata` directory as an MO2 mod.

This repository contains the Contacts tab, its custom PDA-dialogue API, localization, UI resources and the support scripts needed to keep task contacts and remote task turn-in working. The support scripts were moved into this module from the former Task Rules part so that Contacts does not require another module from this repository.

## Custom PDA dialogues

Create a dialogue from another Lua script. The player's selected answer is automatically added to the transcript. Inside its callback, append NPC lines and install the choices for the next step:

```lua
local dialog_id = pdax_dialog.create_dialog(
    "ui\\ui_noise",
    "Нам нужно кое-что обсудить.",
    {
        function(talk)
            pdax_dialog.add_line(talk, false, "Ты не выполнил работу в срок.")
            pdax_dialog.set_answers(talk, {
                function(talk)
                    pdax_dialog.add_line(talk, false, "Врёшь.")
                    pdax_dialog.set_answers(talk, {
                        function(talk)
                            pdax_dialog.add_line(talk, false, "Ладно. На этом всё.")
                            pdax_dialog.set_answers(talk, {
                                function(talk)
                                    pdax_dialog.close_dialog(talk)
                                end
                            }, {
                                "st_my_dialog_acknowledge"
                            })
                        end
                    }, {
                        "st_my_dialog_end"
                    })
                end
            }, {
                "st_my_dialog_explain"
            })
        end
    },
    {
        "st_my_dialog_what"
    },
    100
)
```

Available functions:

- `pdax_dialog.add_line(talk, is_player, message)` — append a line to the transcript. Use `false` for the NPC and `true` for the player. The selected answer is added automatically.
- `pdax_dialog.set_answers(talk, answers, answers_string)` — replace the available choices for the next step.
- `pdax_dialog.close_dialog(talk)` — end the conversation and remove its contact.
- `pdax_dialog.remove_dialog(dialog_id)` — remove a dialogue by its ID.

Closing the conversation window with the built-in Close button does not end the dialogue. Its transcript and current choices are retained, and the player can reopen the contact to continue. A custom dialogue is runtime-only: register it again after a save is loaded.

The UI supports up to 8 choices per step. Answer labels are localization string IDs.

## Notes

- The Contacts tab is unavailable in Warfare and on PDA models that do not provide the Contacts tab.
- The built-in task conversation rules remain in place. Some tasks must still be handed in in person.
- The nearby-contact radius is configurable through the Contacts MCM page.
- The map integration uses the game's map when the separate Better Tasklist map tab is not installed.

The source is based on **PDA Expanded by Expand**. See [LICENSE](LICENSE) for the applicable license and attribution.
