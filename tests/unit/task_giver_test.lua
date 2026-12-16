local T = require("harness")

local function setup()
	local w = { objects = {}, calls = {}, callbacks = {}, task_info = {} }
	w.add = function(id, name) w.objects[id] = { name = function() return name end } end
	w.talk = function(id) w.partner = id and { id = function() return id end } or nil end
	local class = { give_task = function(_, id, giver) w.calls[#w.calls + 1] = id .. ":" .. tostring(giver) w.task_info[id] = {} return "result" end }
	w.class = class
	w.script = T.load_script("../../10 Better Tasklist/gamedata/scripts/pdax_task_giver", {
		db = { actor = { get_talking_npc = function() return w.partner end } },
		alife_object = function(id) return w.objects[id] end,
		task_manager = { CRandomTask = class, get_task_manager = function() return { task_info = w.task_info } end },
		RegisterScriptCallback = function(name, fn) w.callbacks[name] = fn end,
	})
	w.script.on_game_start()
	w.callbacks.on_game_load()
	w.callbacks.on_game_load()
	w.add(7, "doctor")
	return w
end

T.test("a task without a giver gets the NPC the player talks to", function()
	local w = setup()
	w.talk(7)
	T.eq(w.class.give_task({}, "a"), "result")
	T.eq(table.concat(w.calls, "|"), "a:nil")
	T.eq(w.script.get_giver_id("a", nil), 7)
end)

T.test("the game's own giver wins and replaces a remembered one", function()
	local w = setup()
	w.talk(7)
	w.class.give_task({}, "a")
	T.eq(w.script.get_giver_id("a", 9), 9)
	w.class.give_task({}, "a", 9)
	T.eq(w.script.get_giver_id("a", nil), nil)
end)

T.test("no conversation: unknown", function()
	local w = setup()
	w.class.give_task({}, "a")
	T.eq(w.script.get_giver_id("a", nil), nil)
end)

T.test("an id used by another object, or gone: unknown", function()
	local w = setup()
	w.talk(7)
	w.class.give_task({}, "a")
	w.add(7, "boar")
	T.eq(w.script.get_giver_id("a", nil), nil)
	w.objects[7] = nil
	T.eq(w.script.get_giver_id("a", nil), nil)
end)

T.test("saved and loaded, finished tasks dropped, old saves work", function()
	local w = setup()
	w.talk(7)
	w.class.give_task({}, "a")
	w.class.give_task({}, "b")
	w.task_info.b = nil
	local data = {}
	w.callbacks.save_state(data)
	T.eq(data.pdax_task_givers.tasks.b, nil)
	local v = setup()
	v.callbacks.load_state(data)
	T.eq(v.script.get_giver_id("a", nil), 7)
	v.callbacks.load_state({})
	T.eq(v.script.get_giver_id("a", nil), nil)
end)

return T.run()
