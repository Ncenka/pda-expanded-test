local T = require("harness")

local R, F10 = 19, 68
local RELOAD = 11

local function setup(o)
	local w = { callbacks = {}, pressed = {}, events = {}, quit = false }
	local input = { on_key_press = function() return false end }
	w.input, w.original = input, input.on_key_press
	local menu = { on = true, IsShown = function() return true end, IsEnabled = function(self) return self.on end }
	T.load_script("../../00 Core/gamedata/scripts/pdax_pda", {
		hpio_mcm = { get = function(k) if k == "lower_pda_key_alone" then return o.alone ~= false end return o.key or R end },
		key_bindings = { kWPN_RELOAD = RELOAD, kWPN_FUNC = 12 },
		get_console_cmd = function() return true end,
		exec_console_cmd = function() end,
		bind_to_dik = function() return o.reload_key or F10 end,
		dik_to_bind = function(key) return key == (o.reload_key or F10) and RELOAD or 0 end,
		db = { actor = { active_slot = function() return o.slot or 14 end } },
		ActorMenu = { get_pda_menu = function() return menu end },
		printf = function() end,
		time_global = function() return 0 end,
		CreateTimeEvent = function(_, name, _, f) if name == "lower_pda" then w.events[#w.events + 1] = f end end,
		RegisterScriptCallback = function(name, f) w.callbacks[name] = f end,
		level_input = input,
		-- the engine asks level_input first; another mod answers the PDA key with Escape
		level = { press_action = function(k)
				if k == F10 and o.escape and not input.on_key_press(1) then w.quit = true end
				if input.on_key_press(k) then return end
				w.pressed[#w.pressed + 1] = k
				menu.on = false
			end, release_action = function() if o.release_fails then error("release") end end },
	}).on_game_start()
	w.menu = menu
	w.key = function(key)
		local flags = { ret_value = true }
		w.callbacks.on_before_key_press(key, 0, false, flags)
		T.eq(flags.ret_value, true) -- never eaten
		return #w.events
	end
	return w
end

T.test("R presses the game's reload key later, outside the key callback", function()
	local w = setup({})
	T.eq(w.key(R), 1)
	T.eq(#w.pressed, 0)
	T.eq(w.events[1](), true)
	T.eq(w.pressed[1], F10)
	T.eq(w.key(R), 1) -- already lowered
end)

T.test("an Escape sent from inside our key press does not reach the PDA", function()
	local w = setup({ escape = true })
	w.key(R)
	w.events[1]()
	T.eq(w.quit, false)
	T.eq(w.pressed[1], F10)
	T.eq(w.input.on_key_press, w.original)
end)

T.test("with blocking off in MCM, other keys reach the game and the mods", function()
	local w = setup({ escape = true, alone = false })
	w.key(R)
	w.events[1]()
	T.eq(w.quit, true)
	T.eq(w.input.on_key_press, w.original)
end)

T.test("a failing key release still puts the game's key handler back", function()
	local w = setup({ release_fails = true })
	w.key(R)
	w.events[1]()
	T.eq(w.pressed[1], F10)
	T.eq(w.input.on_key_press, w.original)
end)

T.test("a PDA lowered or put away in between is left alone", function()
	local w = setup({})
	w.key(R)
	w.menu.on = false
	T.eq(w.events[1](), true)
	T.eq(#w.pressed, 0)
end)

T.test("other keys, a weapon in hands, and R as the game's own reload key do nothing", function()
	T.eq(setup({}).key(1), 0)
	T.eq(setup({ slot = 2 }).key(R), 0)
	T.eq(setup({ reload_key = R }).key(R), 0)
	T.eq(setup({ key = -1 }).key(R), 0)
end)

return T.run()
