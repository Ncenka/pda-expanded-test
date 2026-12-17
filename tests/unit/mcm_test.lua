local T = require("harness")

local PARTS = {
	pda_map_tasks_mcm = "12 Task Rules", pda_taskboard_mcm = "20 Better Taskboard",
	pdax_contacts_mcm = "11 Better Contacts", socpda_mcm = "30 Expanded PDA Statistic",
	expand_pda_notes_mcm = "40 PDA Notes", pda_notif_sounds_mcm = "50 Expanded Notification Sounds",
	catsy_paw_mcm = "65 Waypoint and Map Pins", mac_mcm = "80 FE PDA App Access",
}

local function setup(store, foreign)
	local config = { saves = 0 }
	function config:r_value(_, key) return store[key] end
	function config:w_value(_, key, value) store[key] = value end
	function config:save() self.saves = self.saves + 1 end
	local stubs = {
		axr_main = { config = config },

		DIK_keys = setmetatable({}, { __index = function() return 1 end }),
		socpda_core = { get_defaults = function() return setmetatable({}, { __index = function() return true end }) end },
		zzz_pda_notif_sounds = {
			get_categories = function() return { { "task", "pdans_tasks" } }, { "pdans_tasks" } end,
			get_sound_choices = function() return { { "default" } } end,
		},
	}
	-- engine UI classes of mac_mcm
	stubs.class = function(name) stubs[name] = T.permissive(name) return function() end end
	stubs.super = function() end
	for name, folder in pairs(PARTS) do
		stubs[name] = name == foreign and {} or T.load_script("../../" .. folder .. "/gamedata/scripts/" .. name, stubs)
	end
	stubs.pda_taskboard_mcm.taskboard_text_fit_mcm = T.load_script("../../20 Better Taskboard/gamedata/scripts/taskboard_text_fit_mcm", stubs)
	return T.load_script("../../00 Core/gamedata/scripts/hpio_mcm", stubs), config
end

local function options(group, path, out)
	for _, item in ipairs(group.gr) do
		if item.gr then
			options(item, path .. "/" .. item.id, out)
		else
			out[path .. "/" .. item.id] = item
		end
	end
	return out
end

T.test("every part is a page of one entry and keeps its string ids", function()
	local root = setup({}).on_mcm_load()
	T.eq(root.id, "pdax")
	T.eq(#root.gr, 9)
	local all = options(root, "pdax", {})
	for _, path in ipairs({ "pda_map_tasks/compensation_percent", "pda_taskboard/taskboard_key", "pdax_contacts/nearby_radius",
		"socpda/socpda_stats/stats_tab", "expand_pda_notes/opacity", "pawsys/pawgen/uisound", "pda_apps/big_icons",
		"hpio/lower_pda_key" }) do
		T.eq(all["pdax/" .. path] and all["pdax/" .. path].hint, (path:gsub("/", "_")))
	end
	T.eq(all["pdax/pda_taskboard/text_fit_long_name"].hint, "taskboard_text_fit_long_name")
	T.eq(all["pdax/pda_notif_sounds/pdans_tasks/task_snd"].hint, "pda_notif_sounds_snd")
end)

T.test("old values move once, newer ones stay", function()
	local store = { ["expand_pda_notes/opacity"] = 55, ["pda_apps/big_icons"] = false, ["socpda/socpda_stats/stats_tab"] = false,
		["hpio/map_zoom"] = 12, ["pdax/hpio/map_zoom"] = 20 }
	local mcm, config = setup(store)
	mcm.on_mcm_load()
	T.eq(store["pdax/expand_pda_notes/opacity"], 55)
	T.eq(store["pdax/pda_apps/big_icons"], false)
	T.eq(store["pdax/socpda/socpda_stats/stats_tab"], false)
	T.eq(store["pdax/hpio/map_zoom"], 20)
	T.eq(config.saves, 1)
	mcm.on_mcm_load()
	T.eq(config.saves, 1)
end)

T.test("text fit values of the former page move to Better Taskboard, the newest one wins", function()
	local store = { ["pdax/taskboard_text_fit/enabled"] = false, ["taskboard_text_fit/enabled"] = true, ["taskboard_text_fit/long_name"] = 2 }
	local mcm, config = setup(store)
	mcm.on_mcm_load()
	T.eq(store["pdax/pda_taskboard/text_fit_enabled"], false)
	T.eq(store["pdax/pda_taskboard/text_fit_long_name"], 2)
	mcm.on_mcm_load()
	T.eq(config.saves, 1)
end)

T.test("another mod's script without our page is skipped", function()
	T.eq(#setup({}, "mac_mcm").on_mcm_load().gr, 8)
end)

return T.run()
