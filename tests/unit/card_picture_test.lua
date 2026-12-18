local T = require("harness")

-- After 2.6.1: an untaken "Recover Sidorovich's Shipment" showed the engine's blurry 42x37 compass on the taskboard
local function card_icon(captured, from_ltx)
	local cards = T.load_script("../../20 Better Taskboard/gamedata/scripts/pda_taskboard_cards", {
		level = { object_by_id = function() return nil end },
		game = { translate_string = function(s) return s end },
		pda_taskboard_utils = {
			split_legacy_details = function() return nil, nil end,
			clean_title = function(s) return s end,
		},
	})
	local card = cards.build_task_card({ task_id = "rioc", npc_id = 1, npc_community = "trader" }, {
		task_ini_value = function(_, key) return key == "title" and "Shipment" or nil end,
		captured_legacy_details = function() return { task_icon = captured } end,
		task_icon = function() return from_ltx end,
		hide_variants = true,
	})
	return card.icon
end

T.test("the default picture a quest's message carries becomes our compass", function()
	T.eq(card_icon("ui_pda2_mtask_overlay", nil), "ui_iconsTotal_storyline")
end)
T.test("the default picture from the ltx becomes our compass", function()
	T.eq(card_icon(nil, "ui_pda2_mtask_overlay"), "ui_iconsTotal_storyline")
end)
T.test("other pictures stay", function()
	T.eq(card_icon("ui_inGame2_Odin_vistrel", nil), "ui_inGame2_Odin_vistrel")
	T.eq(card_icon(nil, nil), "ui\\ui_noise")
end)

return T.run()
