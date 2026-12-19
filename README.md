# Better Contacts

A lightweight Contacts tab for the S.T.A.L.K.E.R. Anomaly PDA.

Install the gamedata directory from src/11 Better Contacts as an MO2 mod.

The tab contains only contacts explicitly registered by another Lua script. It does not scan for nearby NPCs and does not include task management, task completion/cancellation, trading, or map-location features.

## Registering contacts

Pass a live NPC object. The module reads and stores the NPC's name, icon, community, rank and reputation at registration time:

\`\`\`lua
local contact_id = pdax_contacts.add_contact(npc)
\`\`\`

Or pass a table with the display parameters:

\`\`\`lua
local contact_id = pdax_contacts.add_contact({
    id = "danila_extremist",
    name = "Danila Extremist",
    icon = "ui_inGame2_neutral_a",
    community = "stalker",
    rank = "veteran",
    reputation = 500,
    description = "Available for contact",
    priority = 10,
})
\`\`\`

Supported fields: id/contact_id, object_id, name, icon, community, rank, reputation, description and priority. The id is optional; generated ids are used when it is omitted. For a live NPC object, its game object id is used when available.

Registering the same identifier again updates the existing contact. Contact display data is saved in mdata, so the contact remains visible when the NPC is offline or its live object is unavailable.

Remove a contact with:

\`\`\`lua
pdax_contacts.remove_contact(contact_id)
\`\`\`

## Custom conversations

Create a conversation for a contact:

\`\`\`lua
local dialog_id = pdax_dialog.create_dialog(
    npc,
    "We need to discuss something.",
    {
        function(talk)
            pdax_dialog.add_line(talk, false, "I have a job for you.")
            pdax_dialog.set_answers(talk, {
                function(talk)
                    pdax_dialog.add_line(talk, false, "Good. I'll be waiting.")
                    pdax_dialog.set_answers(talk, {
                        function(talk)
                            pdax_dialog.close_dialog(talk)
                        end
                    }, { "st_my_dialog_close" })
                end
            }, { "st_my_dialog_accept" })
        end
    },
    { "st_my_dialog_offer" },
    100
)
\`\`\`

The first argument may be a live NPC object, a descriptor table, or an icon string (the legacy form). An NPC object or descriptor table is registered automatically. To attach a conversation to an existing contact, pass its contact_id as the seventh argument.

Available dialogue functions:

- pdax_dialog.add_line(talk, is_player, message) — append a line to the transcript.
- pdax_dialog.set_answers(talk, answers, answers_string) — replace the available choices. Each callback must have a matching localization id.
- pdax_dialog.close_dialog(talk) — end the conversation; the contact remains registered.
- pdax_dialog.remove_dialog(dialog_id) — remove a conversation without removing its contact.
- pdax_contacts.remove_contact(contact_id) — remove the contact itself.

The selected player answer is added to the transcript automatically. Closing the conversation window only hides it; reopening the contact resumes the same conversation. Dialogue callbacks are runtime-only and must be registered again after loading a save. Contact display data itself is persistent.

The UI supports up to eight choices per dialogue step.
