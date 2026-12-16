local T = require("harness")

local ZOOM, QUIT, RELOAD = 20, 10, 11

local function setup(o)
	local w = { callbacks = {}, pressed = 0, events = {} }
	local menu = { on = true, IsShown = function() return true end, IsEnabled = function(self) return self.on end,
		GetActiveSection = function() return o.tab or "eptRelations" end }
	T.load_script("../../00 Core/gamedata/scripts/pdax_pda", {
		hpio_mcm = { get = function() return o.setting ~= false end },
		key_bindings = { kQUIT = QUIT, kWPN_ZOOM = ZOOM, kWPN_RELOAD = RELOAD, kWPN_FUNC = 12 },
		get_console_cmd = function() return true end,
		exec_console_cmd = function() end,
		bind_to_dik = function() return o.reload_key or 2 end,
		dik_to_bind = function(key) return key == 2 and RELOAD or 0 end,
		db = { actor = { active_slot = function() return 14 end } },
		ActorMenu = { get_pda_menu = function() return menu end },
		printf = function() end,
		CreateTimeEvent = function(_, _, _, f) w.events[#w.events + 1] = f end,
		RegisterScriptCallback = function(name, f) w.callbacks[name] = f end,
		level = { press_action = function() w.pressed = w.pressed + 1 menu.on = false end, release_action = function() end },
	}).on_game_start()
	w.menu = menu
	w.key = function(bind)
		local flags = { ret_value = true }
		w.callbacks.on_before_key_press(1, bind, false, flags)
		return flags.ret_value
	end
	return w
end

T.test("the aim key is eaten and the PDA is lowered later, outside the key callback", function()
	local w = setup({})
	T.eq(w.key(ZOOM), false)
	T.eq(w.pressed, 0)
	T.eq(w.events[1](), true)
	T.eq(w.pressed, 1)
	T.eq(w.key(ZOOM), true) -- lowered: the engine raises it
end)

T.test("a PDA put away in between is left alone", function()
	local w = setup({})
	w.key(ZOOM)
	w.menu.on = false
	T.eq(w.events[1](), true)
	T.eq(w.pressed, 0)
end)

T.test("Esc, the map tab, the option off and an unbound key are not touched", function()
	T.eq(setup({}).key(QUIT), true)
	T.eq(setup({ tab = "eptTasks" }).key(ZOOM), true)
	T.eq(setup({ setting = false }).key(ZOOM), true)
	T.eq(setup({ reload_key = 0 }).key(ZOOM), true)
end)

return T.run()
