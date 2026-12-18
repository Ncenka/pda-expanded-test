local T = require("harness")

-- 2.5.8: corpse quests ("Recover <trader>'s Shipment") show the picture of the item the quest spawned
local function setup(item_section, listed)
	local vars, saved_calls = {}, 0
	local class = { give_task = function() end, get_icon_name = function() return "ui_iconsTotal_storyline" end }
	local module_state = { ["rioc_task"] = { item_id = 77 } }
	T.load_script("../../02 Quest item pictures/gamedata/scripts/zzz_quest_item_pictures", {
		ini_file = function()
			return { line_exist = function(_, _, key) return key == listed end }
		end,
		printf = function() end,
		tasks_fetch = { postpone_fetch_for_next_frame = function() end },
		task_functor = { general_fetch_task = function() end, general_warfare_fetch_task = function() end },
		task_objects = { CGeneralTask = class },
		hpio_mcm = { get = function() return true end },
		db = { actor = {} },
		task_manager = { task_ini = { r_string_ex = function(_, id)
			return id == "rioc_task" and "recover_item_on_corpse_status_functor" or "other"
		end } },
		load_var = function(_, key) return vars[key] end,
		save_var = function(_, key, value) vars[key] = value saved_calls = saved_calls + 1 end,
		alife_object = function(id)
			if id == 77 and item_section then return { section_name = function() return item_section end } end
		end,
		tasks_recover_item_on_corpse = { save_state = function(m) m.tasks_rioc = module_state end },
	}).on_game_start()
	return class, vars, function() return saved_calls end, module_state
end

T.test("corpse quest shows its item's picture and keeps it after the item is gone", function()
	local class, vars, calls = setup("af_fireball", "af_fireball")
	T.eq(class.get_icon_name({ id = "rioc_task" }), "qip_af_fireball")
	T.eq(vars["rioc_task_qip_item"], "af_fireball")
	T.eq(calls(), 1)
	T.eq(class.get_icon_name({ id = "rioc_task" }), "qip_af_fireball")
	T.eq(calls(), 1)
end)

T.test("corpse quest keeps the quest's own picture for an item without one, or before the item exists", function()
	local class = setup("af_other", "af_fireball")
	T.eq(class.get_icon_name({ id = "rioc_task" }), "ui_iconsTotal_storyline")
	class = setup(nil, "af_fireball")
	T.eq(class.get_icon_name({ id = "rioc_task" }), "ui_iconsTotal_storyline")
end)

T.test("other quests are not touched", function()
	local class = setup("af_fireball", "af_fireball")
	T.eq(class.get_icon_name({ id = "other_task" }), "ui_iconsTotal_storyline")
end)

return T.run()
