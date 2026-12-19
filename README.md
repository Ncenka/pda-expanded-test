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

## Table-driven conversations

Create a phrase table. Every phrase is an array with five values:

\`\`\`lua
phrase = {
    id,             -- numeric phrase id
    "text_id",      -- localization string id, translated with game.translate_string
    { functions },  -- optional functions to call when this phrase is spoken/selected
    { next_ids },   -- next phrase ids; nil or {} ends the conversation
    is_player       -- false: NPC phrase; true: player choice
}
\`\`\`

Example:

\`\`\`lua
local danila_dialog = {
    phrase_0 = {
        0,
        "fe_bring_package_start",
        nil,
        { 1, 2 },
        false
    },

    -- Accept
    phrase_1 = {
        1,
        "fe_danila_pda_accept_choice",
        {
            function()
                give_info("fe_bring_package_quest_started")
            end,
            function()
                xr_effects.create_squad(nil, nil, {
                    "fe_danila_extremist_nov_squad",
                    "esc_smart_terrain_2_12"
                })
            end,
            function()
                mlr_utils.give_task("fe_bring_package_quest")
            end
        },
        { 3 },
        true
    },

    -- Refuse
    phrase_2 = {
        2,
        "fe_start_deliver_danila_8",
        {
            function()
                give_info("fe_refused_deliver_danila")
            end
        },
        { 4 },
        true
    },

    -- NPC response after accepting
    phrase_3 = {
        3,
        "fe_danila_pda_accept_reply",
        nil,
        nil,
        false
    },

    -- NPC response after refusing
    phrase_4 = {
        4,
        "fe_start_deliver_danila_10",
        nil,
        nil,
        false
    }
}
\`\`\`

Create the dialogue with the speaker/contact specified separately from the phrase table:

\`\`\`lua
local contact_id = pdax_contacts.add_contact({
    id = "danila_extremist",
    name = game.translate_string("st_fe_danila_extremist"),
    icon = "ui_inGame2_neutral_a",
    community = "stalker",
    rank = "veteran",
    reputation = 500,
})

local dialog_id = pdax_dialog.create_dialog(
    nil,              -- speaker is supplied via the existing contact below
    danila_dialog,    -- phrase table
    100,              -- contact priority
    contact_id        -- existing contact id
)
\`\`\`

If the NPC object itself should register the contact, pass it as the first argument and omit contact_id. The first argument can also be an icon string; in that case use the sixth npc_name argument for the speaker's localization ID:

\`\`\`lua
local dialog_id = pdax_dialog.create_dialog(npc, danila_dialog, 100)
\`\`\`

The starting phrase defaults to ID 0. An alternative starting phrase ID can be passed as the fifth argument:

\`\`\`lua
pdax_dialog.create_dialog(npc, danila_dialog, 100, nil, 10)
\`\`\`

### Phrase flow rules

- The starting phrase is processed immediately. In the example, phrase 0 is spoken by the NPC.
- When an NPC phrase points to player phrases, those phrases appear as selectable answer buttons.
- Selecting a player phrase adds it to the transcript, executes its functions in order, then processes its next phrase IDs.
- NPC phrases are spoken automatically as soon as they are reached; their functions are executed immediately after the line is added.
- nil or an empty next-phrase list ends the conversation without deleting the contact or closing the conversation window.
- A player phrase can have one next NPC phrase or a list of further player choices. An NPC phrase should point to a single automatic next phrase. A list of player phrase IDs is interpreted as a set of player choices.
- A maximum of eight player choices is displayed at each step.
- Every phrase ID must be unique. Phrase text is passed through game.translate_string, so normally use localization IDs.
- Phrase functions must be function values, not function calls. Use function() give_info("some_info") end, not give_info("some_info") inside the table; the latter would run while the table is being created. Each function is called with talk and phrase_id arguments, which can be ignored if they are not needed.

### Dialogue API

- pdax_dialog.create_dialog(npc, phrases, priority, contact_id, start_phrase_id, npc_name) — create a phrase-table conversation.
- pdax_dialog.get_dialog_for_contact(contact_id) — get the active dialogue attached to a contact.
- pdax_dialog.start_custom(dialog_id) — get the current conversation object by its id.
- pdax_dialog.add_line(talk, is_player, message) — append a line manually.
- pdax_dialog.set_answers(talk, answers, answers_string) — replace answer buttons manually with callback functions and localization IDs.
- pdax_dialog.close_dialog(talk) — end the conversation; the contact remains registered.
- pdax_dialog.remove_dialog(dialog_id) — remove a conversation without removing its contact.
- pdax_dialog.choose(talk, index) — process a selected answer. The UI calls this automatically.

The selected player phrase is added to the transcript automatically. Closing the conversation window only hides it; reopening the contact resumes the current conversation. Dialogue phrase tables and functions are runtime-only and must be registered again after loading a save. Contact display data itself is persistent.

## Persistence and UI

Contact data is saved in mdata. This includes the displayed name, icon, community, rank, reputation, description and priority.

The PDA tab displays only explicitly registered contacts. It shows contact identity and details, the conversation transcript, and up to eight answer choices. The list refreshes periodically while the tab is open.

The selected player response is automatically recorded in the transcript. Closing the conversation window hides it without deleting the dialogue. close_dialog() ends the conversation but does not remove the contact; remove_contact() removes the contact and its linked conversation.
