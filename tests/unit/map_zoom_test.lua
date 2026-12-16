local T = require("harness")

T.test("the file is written only when the value changed", function()
	local disk, writes, value = "![global_map]\r\nmax_zoom = 27.0\r\n", 0, 27
	local callbacks = {}
	local env = T.load_script("../../60 Map Zoom/gamedata/scripts/pdax_map_zoom", {
		hpio_mcm = { get = function() return value end },
		getFS = function() return { update_path = function(_, _, name) return name end } end,
		RegisterScriptCallback = function(name, fn) callbacks[name] = fn end,
		printf = function() end,
		io = { open = function(_, mode)
			return { read = function() return disk end, close = function() end,
				write = function(_, text) disk = text writes = writes + 1 end }
		end },
	})
	env.on_game_start()
	callbacks.actor_on_first_update()
	T.eq(writes, 0)
	value = 12
	callbacks.on_option_change()
	T.eq(disk, "![global_map]\r\nmax_zoom = 12.0\r\n")
	callbacks.on_option_change()
	T.eq(writes, 1)
end)

return T.run()
