-- The panel behind the tab buttons, with the engine's own DXML parser and the game's own PDA files (reference\)
local T = require("harness")
local ROOT = os.getenv("LUA_TEST_SRC") .. "/../../../../../"
local DXML = "../../../../../reference/repos/xray-monolith-baseline/gamedata/scripts/"

local function explode(str, sep, plain)
	local out, from = {}, 1
	while true do
		local a, b = str:find(sep, from, plain)
		out[#out + 1] = str:sub(from, (a or 0) - 1):match("^%s*(.-)%s*$")
		if not a then return out end
		from = b + 1
	end
end

local handler
local shared = {
	printf = function() end,
	printf_me = function() end,
	is_empty = function(t) return not t or next(t) == nil end,
	str_explode = explode,
	str_explode_lim = function(str, sep, n)
		local a, b = str:find(sep)
		return a and { str:sub(1, a - 1), str:sub(b + 1) } or { str }
	end,
	try = function(f, ...) return f(...) end,
	trim = function(s) return (s:gsub("^%s+", ""):gsub("%s+$", "")) end,
	one_space = function(s) return (s:gsub("%s+", " ")) end,
	dup_table = function(t) local r = {} for k, v in pairs(t) do r[k] = v end return r end,
	RegisterScriptCallback = function(_, f) handler = f end,
	SendScriptCallback = function(_, ...) handler(...) end,
	k2t_table = function(t) local r = {} for k in pairs(t) do r[#r + 1] = k end return r end,
	getFS = function()
		return { file_list_open_ex = function() return { Size = function() return 0 end } end }
	end,
	FS = { FS_ListFiles = 1, FS_RootOnly = 2 },
	bit_or = function(a, b) return a + b end,
}
shared.slaxml = T.load_script(DXML .. "slaxml", shared)
T.load_script("../../00 Core/gamedata/scripts/modxml_pdax_header", shared).on_xml_read()
local dxml = T.load_script(DXML .. "dxml_core", shared)

local function patched(file)
	local f = assert(io.open(ROOT .. "reference/anomaly-1.5.3/configs/ui/" .. file, "rb"))
	local text = f:read("*a")
	f:close()
	return dxml.COnXmlRead("ui\\" .. file, text)
end

local function node(text, name)
	local tag = assert(text:match("<" .. name .. "%s[^>]*>"), name)
	return tonumber(tag:match('%sx="([^"]+)"')), tonumber(tag:match('%sy="([^"]+)"')), tonumber(tag:match('height="([^"]+)"'))
end

T.test("a panel behind the buttons alone leaves the screen, the node stays", function()
	for file, name in pairs({ pda_tasks_16 = "background", pda_logs_16 = "background", pda_encyclopedia_16 = "frame1",
		pda_radio_16 = "frame1", pda_warfare_16 = "frame1" }) do
		local x, y = node(patched(file .. ".xml"), name)
		T.eq(x, -5000)
		T.eq(y, -5000)
	end
	local _, y = node(patched("pda_tasks_16.xml"), "line_devider")
	T.eq(y, -5000)
end)

T.test("a panel with content begins below the buttons, its lines stay where they were", function()
	local text = patched("pda_ranking_16.xml")
	local x, y, h = node(text, "background")
	T.eq(x, 28)
	T.eq(y, 87)
	T.eq(h, 152)
	local _, line_y = node(text, "auto_frameline")
	T.eq(line_y, 95 - 46)
	_, y, h = node(patched("pda_relations_16.xml"), "frame")
	T.eq(y, 87)
	T.eq(h, 444)
end)

T.test("the map begins below its filter buttons, its bottom and the navigation buttons stay", function()
	local text = patched("pda_tasks_16.xml")
	local map = text:match("<map_wnd.-</map_wnd>")
	local _, y, h = node(map, "main_wnd")
	T.eq(y, 156)
	T.eq(y + h, 149 + 555)
	_, _, h = node(map, "level_frame")
	T.eq(h, 516)
	_, _, h = node(map, "main_map_frame")
	T.eq(h, 544)
	T.eq(map:match('<main_map_frame.-<auto_frameline[^>]-height="(%d+)"'), "519")
	_, y = node(text, "btn_nav_parent")
	T.eq(156 + y, 149 + 458)
end)

return T.run()
