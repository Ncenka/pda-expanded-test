local T = require("harness")

-- The notification picture: stretched (whole) or left in the engine's cover mode
local function shown(tex_w, tex_h, box_w, box_h, cover)
	local callback, whole
	T.load_script("../../00 Core/gamedata/scripts/pdax_news_items", {
		news_manager = { relocate_item = function() end },
		RegisterScriptCallback = function(_, f) callback = f end,
	}).on_game_start()
	callback({}, nil, nil, nil, {
		GetCoverTexture = function() return cover ~= false end,
		GetTextureRect = function() return { x1 = 10, y1 = 20, x2 = 10 + tex_w, y2 = 20 + tex_h } end,
		GetWidth = function() return box_w end,
		GetHeight = function() return box_h end,
		SetStretchTexture = function(_, on) whole = on end,
	})
	return whole == true
end

T.test("wide pictures are shown whole on 16:9, portraits keep the engine's crop", function()
	local h = 58
	local w = h * (83 / 47) * .75 -- the box of part 07 in UI units at 16:9
	T.eq(shown(252, 143, w, h), true)
	T.eq(shown(128, 128, w, h), false)
end)

T.test("nothing is changed where the engine doesn't crop, or without a texture rect", function()
	T.eq(shown(252, 143, 41, 29, false), false)
	T.eq(shown(0, 0, 41, 29), false)
end)

-- 2.5.5: a given-away item had only the game's "Item lost" picture
T.test("received and given items get their icon, dialog messages don't", function()
	local callback, asked, talking
	local news = { relocate_item = function() callback({}, nil, nil, nil, {}) end }
	T.load_script("../../00 Core/gamedata/scripts/pdax_news_items", {
		news_manager = news,
		db = { actor = { is_talking = function() return talking end } },
		ini_sys = { section_exist = function(_, sec) asked = sec return false end },
		RegisterScriptCallback = function(_, f) callback = f end,
	}).on_game_start()
	local function sent(kind)
		asked = nil
		news.relocate_item(nil, kind, "bread")
		return asked
	end
	T.eq(sent("in"), "bread")
	T.eq(sent("out"), "bread")
	talking = true
	T.eq(sent("out"), nil)
end)

return T.run()
