local T = require("harness")

-- keys: 1 = Esc, 2 = reload; the fake engine runs the callback again for a pressed key, as level_input does
local function setup(reload_key, setting, enabled, bind)
	local callbacks, pressed, flags = {}, {}, {}
	local menu = { on = enabled, IsShown = function() return true end, IsEnabled = function(self) return self.on end }
	T.load_script("../../00 Core/gamedata/scripts/pdax_pda", {
		hpio_mcm = { get = function() return setting end },
		key_bindings = { kQUIT = 10, kACTIVE_JOBS = 13, kWPN_RELOAD = 11, kWPN_FUNC = 12 },
		get_console_cmd = function() return true end,
		bind_to_dik = function() return reload_key end,
		dik_to_bind = function(key) return key == 2 and 11 or 0 end,
		db = { actor = { active_slot = function() return 14 end } },
		ActorMenu = { get_pda_menu = function() return menu end },
		printf = function() end,
		RegisterScriptCallback = function(name, f) callbacks[name] = f end,
		level = {
			press_action = function(key)
				pressed[#pressed + 1] = key
				flags.ret_value = true
				callbacks.on_before_key_press(key, 11, false, flags)
				menu.on = false
			end,
			release_action = function() end,
		},
	}).on_game_start()
	return function()
		flags.ret_value = true
		callbacks.on_before_key_press(1, bind or 10, false, flags)
		return flags.ret_value, #pressed
	end
end

T.test("first Esc lowers the PDA and is eaten, the second reaches the game", function()
	local esc = setup(2, true, true)
	local passed, presses = esc()
	T.eq(passed, false)
	T.eq(presses, 1)
	passed, presses = esc()
	T.eq(passed, true)
	T.eq(presses, 1)
end)

T.test("the PDA key lowers the PDA the same way", function()
	local key = setup(2, true, true, 13)
	T.eq((key()), false)
	T.eq((key()), true)
end)

T.test("Esc works as usual with the option off or the key not bound", function()
	T.eq((setup(2, false, true)()), true)
	T.eq((setup(0, true, true)()), true)
end)

return T.run()
