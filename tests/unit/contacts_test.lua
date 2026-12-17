local T = require("harness")

local DIR = "../../11 Better Contacts/gamedata/scripts/"
local HOUR, DAY = 3600, 24 * 3600

-- A small world: people = { [id] = { name, section, alive, ... } }, tasks in progress, game seconds
local function setup()
	local w = { now = 0, people = {}, tasks = {}, stories = {}, callbacks = {} }
	w.add = function(id, name, section, extra)
		local p = { id = id, dead = false }
		p.name = function() return name end
		p.section_name = function() return section end
		p.clsid = function() return "stalker" end
		p.alive = function() return not p.dead end
		p.character_name = function() return name end
		p.character_icon = function() return "" end
		p.community = function() return "stalker" end
		p.reputation = function() return 0 end
		for k, v in pairs(extra or {}) do p[k] = v end
		w.people[id] = p
		return p
	end
	w.env = T.load_script(DIR .. "pdax_contacts", {
		AC_ID = 0,
		clsid = { online_offline_group_s = "squad" },
		alife_object = function(id) return w.people[id] end,
		alife = function() return { level_name = function(_, l) return l end } end,
		level = { object_by_id = function() return nil end, get_start_time = function() return 0 end },
		game = { get_game_time = function() return { diffSec = function() return w.now end } end, translate_string = function(s) return s end },
		IsStalker = function(_, c) return c == "stalker" end,
		IsTrader = function(_, c) return c == "trader" end,
		story_objects = { story_id_by_object_id = w.stories, object_id_by_story_id = {} },
		alife_storage_manager = { get_state = function() return { actor_contacts = w.old } end },
		ranks = { get_obj_rank_name = function() return "novice" end },
		db = { OnlineStalkers = {}, actor = { position = function() return {} end } },
		ui_mcm = { get = function(path) return path == "pdax/pdax_contacts/nearby_radius" and 68 or nil end },
		pdax_task_giver = { get_giver_id = function(_, id) return id end },
		pdax_tasks = {
			log_debug = function() end,
			get_level_id = function() return "l01_escape" end,
			collect_tasks = function() return w.tasks end,
			is_task_ready = function(t) return t.is_ready end,
		},
		RegisterScriptCallback = function(name, fn) w.callbacks[name] = fn end,
	})
	w.env.on_game_start()
	w.task = function(id, giver, ready) w.tasks[#w.tasks + 1] = { id = id, is_ready = ready, obj = { task_giver_id = giver } } end
	w.names = function()
		local t = {}
		for i, e in ipairs(w.env.build_list()) do t[i] = e.name end
		return table.concat(t, ",")
	end
	return w
end

T.test("ready tasks first, then tasks, pinned, traders, the rest", function()
	local w = setup()
	w.add(1, "Anna", "sim_default_stalker_1")
	w.add(2, "Boris", "bar_visitors_barman_stalker_trader")
	w.add(3, "Chief", "sim_default_stalker_2")
	w.add(4, "Dima", "sim_default_stalker_2")
	w.add(5, "Egor", "sim_default_stalker_2")
	for id = 1, 4 do w.env.remember(id) end
	w.env.toggle_pin(3)
	w.task("t1", 4, false)
	w.task("t2", 5, true)
	T.eq(w.names(), "Egor,Dima,Chief,Boris,Anna")
end)

T.test("a task given by a squad belongs to its commander", function()
	local w = setup()
	w.add(4, "Dima", "sim_default_stalker_2")
	w.add(90, "squad", "squad", { clsid = function() return "squad" end, commander_id = function() return 4 end })
	w.task("t1", 90, true)
	T.eq(w.names(), "Dima")
end)

T.test("tasks without a giver, or with one that is gone, share the unknown contact", function()
	local w = setup()
	w.task("t1", nil, true)
	w.task("t2", 77, false)
	local list = w.env.build_list()
	T.eq(#list, 1)
	T.eq(list[1].id, 0)
	T.eq(#list[1].tasks, 2)
	T.eq(list[1].ready, 1)
end)

T.test("ordinary stalkers are forgotten after 7 days, traders, pinned ones and task givers are not", function()
	local w = setup()
	w.add(1, "Anna", "sim_default_stalker_1")
	w.add(2, "Boris", "bar_visitors_barman_stalker_trader")
	w.add(3, "Chief", "sim_default_stalker_2")
	w.add(4, "Dima", "sim_default_stalker_2")
	for id = 1, 4 do w.env.remember(id) end
	w.env.toggle_pin(3)
	w.task("t1", 4, false)
	w.now = 7 * DAY
	T.eq(w.names(), "Dima,Chief,Boris,Anna")
	w.now = 7 * DAY + 1
	T.eq(w.names(), "Dima,Chief,Boris")
end)

T.test("a dead contact stays until the tab is opened again", function()
	local w = setup()
	w.add(1, "Anna", "sim_default_stalker_1").dead = false
	w.env.remember(1)
	w.people[1].dead = true
	T.eq(w.names(), "Anna")
	T.eq(w.names(), "Anna")
	w.env.drop_dead()
	T.eq(w.names(), "")
end)

T.test("an id used by somebody else is not the old contact", function()
	local w = setup()
	w.add(1, "Anna", "sim_default_stalker_1")
	w.env.remember(1)
	w.add(1, "Zorro", "sim_default_stalker_1")
	T.eq(w.names(), "")
end)

T.test("saved and loaded; the game's old list gives unique characters once", function()
	local w = setup()
	w.add(1, "Anna", "sim_default_stalker_1")
	w.add(2, "Wolf", "esc_wolf")
	w.stories[2] = "esc_wolf"
	w.old = { [1] = true, [2] = true, [3] = true }
	w.callbacks.load_state({})
	w.callbacks.actor_on_first_update()
	T.eq(w.names(), "Wolf")
	w.env.remove(2)
	local data = {}
	w.callbacks.save_state(data)
	w.callbacks.load_state(data)
	w.callbacks.actor_on_first_update()
	T.eq(w.names(), "")
end)

T.test("roles", function()
	local role = setup().env.role_of
	T.eq(role("esc_m_trader", "m_trader"), "trader")
	T.eq(role("x", "bar_visitors_barman_stalker_trader"), "barman")
	T.eq(role("x", "jup_b6_scientist_tech"), "mechanic")
	T.eq(role("x", "sim_default_bandit_trader"), nil)
	T.eq(role("x", "esc_wolf"), nil)
end)

T.test("lines: every faction, traders only as NPCs, strangers speak like loners", function()
	local id = setup().env.line_id
	T.eq(id("npc_story", "bandit", 2), "st_pdax_ct_npc_story_bandit_2")
	T.eq(id("npc_items", "trader", 1), "st_pdax_ct_npc_items_trader_1")
	T.eq(id("me_ok", "trader", 1), "st_pdax_ct_me_ok_stalker_1")
	T.eq(id("npc_story", "zombied", 3), "st_pdax_ct_npc_story_stalker_3")
end)

T.test("every line the script can ask for exists in both languages", function()
	local env = setup().env
	for _, lang in ipairs({ "eng", "rus" }) do
		local f = assert(io.open(os.getenv("LUA_TEST_SRC") .. "/../../11 Better Contacts/gamedata/configs/text/" .. lang .. "/ui_st_pdax_contacts_lines.xml", "rb"))
		local text = f:read("*a")
		f:close()
		for kind, count in pairs({ npc_story = 3, npc_items = 3, npc_here = 3, npc_wait = 3, me_ok = 3, me_where = 2 }) do
			for _, faction in ipairs({ "stalker", "trader", "dolg", "freedom", "csky", "ecolog", "killer", "army", "bandit", "monolith", "renegade", "greh", "isg" }) do
				for n = 1, count do
					local id = env.line_id(kind, faction, n)
					T.ok(text:find('"' .. id .. '"', 1, true), lang .. " " .. id)
				end
			end
		end
	end
end)

------------------------------------------------------------------------------------------------------------------
-- Conversation
------------------------------------------------------------------------------------------------------------------
local function talk_setup(rules)
	local w = { calls = {}, gone = {} }
	local tasks = {}
	for id, r in pairs(rules) do tasks[id] = { id = id, obj = {}, rule = r } end
	w.env = T.load_script(DIR .. "pdax_dialog", {
		game = { translate_string = function(s) return s == "st_pdax_ct_which_task" and "You mean %s?" or s end },
		strformat = string.format,
		db = { actor = {} },
		get_actor_true_community = function() return "dolg" end,
		task_manager = { task_ini = { r_string_ex = function(_, id, key) return key == "title" and "title_" .. id or nil end } },
		axr_task_manager = { get_task_complete_text = function(id) return "done_" .. id end },
		pdax_contacts = { line = function(kind, faction) return kind .. ":" .. faction end },
		pdax_tasks = {
			get_task = function(id) return not w.gone[id] and tasks[id] or nil end,
			can_turn_in = function(t) return t.rule.finish == true, t.rule.reason or "ok" end,
			can_cancel = function(t) return t.rule.cancel == true end,
			turn_in = function(id) w.calls[#w.calls + 1] = "finish " .. id return true end,
			cancel = function(id) w.calls[#w.calls + 1] = "cancel " .. id return true end,
		},
	})
	w.giver = { id = 5, name = "Wolf", community = "bandit", alive = true, tasks = {} }
	for _, id in ipairs({ "a", "b", "c" }) do
		if tasks[id] then w.giver.tasks[#w.giver.tasks + 1] = tasks[id] end
	end
	w.log = function(t)
		local out = {}
		for i, l in ipairs(t.log) do out[i] = (l.me and "me " or "npc ") .. l.text end
		return table.concat(out, "|")
	end
	w.acts = function(t)
		local out = {}
		for i, r in ipairs(t.replies) do out[i] = r.act end
		return table.concat(out, ",")
	end
	return w
end

T.test("finish: the task is completed at the NPC's line, with the task's own text", function()
	local w = talk_setup({ a = { finish = true } })
	local t = w.env.start("a", "finish", w.giver)
	T.eq(w.log(t), "me st_ordered_task_query_finished|npc done_a")
	T.eq(table.concat(w.calls, ","), "finish a")
	T.eq(t.processing, "a")
	T.eq(w.acts(t), "close")
end)

T.test("finish not possible remotely: invitation by kind and factions, nothing happens to the task", function()
	for reason, kind in pairs({ storyline = "npc_story", blacklisted = "npc_story", takes_items_remove_item = "npc_items" }) do
		local w = talk_setup({ a = { reason = reason } })
		local t = w.env.start("a", "finish", w.giver)
		T.eq(w.log(t), "me st_ordered_task_query_finished|npc " .. kind .. ":bandit")
		T.eq(t.replies[1].text, "me_ok:dolg")
		T.eq(w.acts(t), "coming,where")
		w.env.choose(t, 2)
		T.ok(not t.closed)
		T.eq(t.log[3].text .. "|" .. t.log[4].text, "me_where:dolg|npc_here:bandit")
		T.eq(w.acts(t), "map,close")
		w.env.choose(t, 1)
		T.ok(t.closed and t.show_map)
		T.eq(#w.calls, 0)
	end
end)

T.test("'I'm coming': the NPC answers before the conversation is closed", function()
	local w = talk_setup({ a = { reason = "storyline" } })
	local t = w.env.start("a", "finish", w.giver)
	w.env.choose(t, 1)
	T.ok(not t.closed)
	T.eq(t.log[3].text .. "|" .. t.log[4].text, "me_ok:dolg|npc_wait:bandit")
	T.eq(w.acts(t), "close")
	w.env.choose(t, 1)
	T.ok(t.closed and not t.show_map)
end)

T.test("an unknown giver can't be shown on the map", function()
	local w = talk_setup({ a = { reason = "storyline" } })
	w.giver.id = 0
	T.eq(w.acts(w.env.start("a", "finish", w.giver)), "coming")
end)

T.test("cancel: nothing is cancelled before the player confirms", function()
	local w = talk_setup({ a = { cancel = true } })
	local t = w.env.start("a", "cancel", w.giver)
	T.eq(w.log(t), "me st_ordered_task_query_cancel|npc You mean title_a?")
	T.eq(w.acts(t), "cancel,next,close")
	T.eq(#w.calls, 0)
	w.env.choose(t, 1)
	T.eq(table.concat(w.calls, ","), "cancel a")
	T.eq(t.processing, "a")
	T.eq(w.acts(t), "close")
end)

T.test("cancel: 'still working on that one' goes to the next task that can be cancelled", function()
	local w = talk_setup({ a = { cancel = true }, b = {}, c = { cancel = true } })
	local t = w.env.start("c", "cancel", w.giver)
	w.env.choose(t, 2)
	T.eq(t.task_id, "a")
	w.env.choose(t, 2)
	T.eq(t.log[#t.log].text, "st_task_none_active")
	T.eq(w.acts(t), "close")
	T.eq(#w.calls, 0)
end)

T.test("a dead giver does not answer, the task can still be dropped", function()
	local w = talk_setup({ a = { cancel = true, reason = "giver_dead" } })
	w.giver.alive = false
	T.eq(w.acts(w.env.start("a", "finish", w.giver)), "close")
	local t = w.env.start("a", "cancel", w.giver)
	T.eq(w.acts(t), "drop,close")
	w.env.choose(t, 1)
	T.ok(t.closed)
	T.eq(table.concat(w.calls, ","), "cancel a")
end)

T.test("a task that is gone starts no conversation", function()
	local w = talk_setup({ a = { finish = true } })
	w.gone.a = true
	T.eq(w.env.start("a", "finish", w.giver), nil)
end)

return T.run()
