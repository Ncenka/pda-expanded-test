"""Generates src\\gamedata from the installed original (Catspaw's PAW 2.4.3).

Run once to (re)create the stripped base: python mods\\pda-expanded\\tools\\waypoints_strip.py <original gamedata dir>
Every edit is asserted, so a different original version stops the script instead of producing a half-strip.
The MCM script and the new strings are hand written and are not touched here.
"""
import json
import re
import shutil
import sys
from pathlib import Path

SRC = Path(sys.argv[1])
OUT = Path(__file__).resolve().parents[1] / "src" / "65 Waypoint and Map Pins" / "gamedata"
VERSION = json.loads((Path(__file__).resolve().parents[1] / "mod.json").read_text())["version"]
ENC = "latin-1"  # byte-for-byte, keeps cp1251 and BOMs


def read(rel):
    return (SRC / rel).read_bytes().decode(ENC).replace("\r\n", "\n")


def write(rel, text):
    path = OUT / rel
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(text.replace("\n", "\r\n").encode(ENC))


class Doc:
    def __init__(self, text):
        self.text = text

    def sub(self, old, new="", count=1):
        found = self.text.count(old)
        assert found == count, f"expected {count} of {old!r}, found {found}"
        self.text = self.text.replace(old, new)

    def span(self, start, end, new=""):
        """Replace from the line holding `start` up to (not including) the line holding `end`."""
        a = self.text.index(start)
        a = self.text.rfind("\n", 0, a) + 1
        b = self.text.index(end, a + len(start))
        b = self.text.rfind("\n", 0, b) + 1
        self.text = self.text[:a] + new + self.text[b:]

    def func(self, name, new=""):
        """Replace (or delete) one top-level function, found by its header."""
        head = re.compile(r"^(?:local )?function " + re.escape(name) + r"[ \t]*\(.*$", re.M)
        hits = list(head.finditer(self.text))
        assert len(hits) == 1, f"function {name}: {len(hits)} definitions"
        m = hits[0]
        if re.search(r"\bend[ \t]*$", m.group(0)):
            end = m.end()
        else:
            close = re.compile(r"^end\b.*$", re.M).search(self.text, m.end())
            assert close, f"function {name}: no end"
            end = close.end()
        self.text = self.text[:m.start()] + new.strip("\n") + self.text[end:]


# ---------------------------------------------------------------------------
# main script
# ---------------------------------------------------------------------------
d = Doc(read("scripts/tasks_placeable_waypoints.script"))

d.span("-- =======================================================================\n--[[    Personal Adjustable Waypoint &",
       "script_version          =", """-- =======================================================================
--[[    Waypoint and Map Pins
    A stripped version of Personal Adjustable Waypoint by Catspaw
    https://www.moddb.com/mods/stalker-anomaly/addons/personal-adjustable-waypoint-for-anomaly-151-152-and-gamma
    Kept: waypoint set / move / edit / remove and map pins with their edit window,
    both from the right-click menu of the PDA map.
    LCtrl + right-click sets or moves the waypoint, LAlt + right-click adds or edits a pin.
-- ===================================================================--]]
""")
d.sub('script_version          = "2.4.3"\nrelease_date            = 20260517',
      f'script_version          = "{VERSION}"\nrelease_date            = 20261216')
d.span("    You may alter any part of this mod", "    SHORTCUTS, FLAGS, DEPENDENCIES", """    Original by Catspaw: "You may alter any part of this mod and do whatever
    you like with it, just give credit where due."
-- =======================================================================
""")

# module state: drop everything that only served removed features
d.sub("local get_next_check    = utils_catspaw_common.get_next_tg_interval\n",
      "local get_next_check    = utils_catspaw_common.get_next_tg_interval\n")
d.sub("local is_living_thing   = utils_catspaw_common.is_living_thing\n")
d.sub("local round2            = utils_catspaw_common.dec2\n")
d.sub("local lerp              = utils_catspaw_common.lerp\n")
d.sub("local bindtext          = utils_catspaw_text.bindtext\nlocal valid_bind        = utils_catspaw_text.valid_bind\n")
d.span("mcm_killswitch          = false", "local icoset_changed    = nil", """-- ======================================================================
""")
d.span("local icoset_changed    = nil", "started                 = false", "")
d.sub("first_mcm_load          = true  -- runtime flag\n")
d.sub("welcome_msg_shown       = false -- if you don't have MCM, setting this true will disable the welcome message\n")
d.span("--mousewheel_override     = false", "-- prep for dropping vanilla support", "")
d.span("local chunk_anon_1 = function", "local default_id            = 15797", "")
d.span("local mcm_update_throttle   = 3019", "local wp_proxcheck_interval = 837", "")
d.span("local widget_hide_delay     = 5000", "local current_active_set    = \"pins\"", """local ping_lifetime         = 60 -- 10 game seconds, lifetime of an unused right-click marker
""")
d.sub('local active_theme          = "classicauto"\nlocal current_set_max       = 1\nlocal current_ico_max       = 1\n')
d.span("local toggle_bind           = DIK_keys.DIK_SEMICOLON", "waypoint_is_scriptzone      = false", "")
d.span("local pin_tooltip_mode      = 2", "--  STRINGS AND LTX DATA", """local pin_tooltip_mode      = 2
-- ======================================================================
enable_wp_proxcheck         = true
show_pins                   = true
local script_zone_changed   = false -- runtime flag
local psw_sidebar_state     = false
widget_active               = false
clear_pin_on_death          = true  -- when set on a living thing, pin will be cleared if it dies
wp_clear_dist               = 5     -- set from MCM

-- ======================================================================
""")
d.span('local cartmode              = "cartmode"', 'local task_id               = "task_placeable_waypoint"',
       """local snd_path              = "catspaw\\\\"
local snd_cycle_blip        = snd_path.."paw_blip"
local snd_place_pin         = snd_path.."paw_pin"
local use_ui_snd            = true
""")
d.sub('get_mcm_or_default_val("pawsys/"', 'get_mcm_or_default_val("pdax/pawsys/"')
d.sub('local pawmenu_path          = "ui_mcm_pawsys_pawmenu_"\n')
d.span("current_body_icon           = nil", 'local default_mapspot       = "paw_pin_redpush32"', "")
d.sub('local smart_terrain_icon    = "paw_pin_magnifier32"\nlocal icon_pingspot         = "paw_ping_alpha50"\n')
d.sub("force_icon_override         = nil -- don't use\n")
d.sub("local script_zones  = {}\nlocal pings         = {}\n", "local script_zones  = {}\n")
d.span("pawdata.smart_pins = {", "--  STRINGS AND LTX DATA" if False else "pins                = pawdata.pins", "")
d.sub("dynamic_faves       = pawdata.dynamic_faves -- not implemented yet\n")

# keybinds, HUD themes: only the pin window's sidebar theme stays
d.span("managed_options = {", "hud_themes = {", """managed_options = {
    -- editing this may cause context menus to behave oddly
    ["wp_set"]          = true,
    ["wp_mov"]          = true,
    ["wp_del"]          = true,
    ["show_all_pins"]   = true,
    ["hide_all_pins"]   = true,
    ["show_label"]      = true,
    ["hide_label"]      = true,
    ["pn_add"]          = true,
    ["pn_del"]          = true,
    ["pn_settings"]     = true,
    ["wp_settings"]     = true,
    ["lock_pin"]        = true,
    ["unlock_pin"]      = true,
    ["convert_to_pin"]  = true,
}

""")
d.span("hud_themes = {", "state_colors = {", """-- icon picker shown beside the pin edit window
hud_themes = {
    ["pin_sidebar"] = {
        name    = "pin_sidebar",
        node    = "pawhudind_pin_sidebar",
        style   = "full",
        tex     = "ui_paw_dialog_sidebar",
        file    = "paw_ui_elements.xml",
        pos     = {x=141,y=46},
        w       = 161.25,
        h       = 188,
    },
}

""")
d.span("local chunk_anon_2 = function", "--[[    GENERAL SYSTEM FUNCTIONS", """-- ======================================================================
""")

# general and pin logic
d.func("paw_enabled_check")
d.func("set_mapspot_colors", """function set_mapspot_colors(id,icon,a,r,g,b)
    if not using_modded_exes then return end
    if not (id and icon and a and r and g and b) then return end
    local pin = pins[id]
    if pin and pin.colors then
        local clr = pin.colors
        local spot = get_mapspot_static(id,icon)
        if spot then spot:SetTextureColor(GetARGB(clr.a, clr.r, clr.g, clr.b)) end
    end
end""")
d.sub("""        if pin.hud then
            show_hud_pin(id)
        end
        if pin.show_label then""", """        if pin.show_label then""")
d.sub("""        if pin.hud then
            hide_hud_pin(id)
        end
""")
d.sub("""    if id then
        remove_mapspot(id, waypoint_mapspot)
        set_pingspot_persistence(id,false)""", """    if id then
        remove_mapspot(id, waypoint_mapspot)
        set_pingspot_persistence(id,false)""")
d.func("dump_script_zones")
d.func("generate_scripted_mapspot_at")
d.func("generate_scripted_mapspot_on")
d.func("spawn_pingspot")
d.func("despawn_pingspot")
d.sub("""    if GUI_PinOpts and GUI_PinOpts:IsShown() then
        -- don't do cleanup while player is editing pin
        return
    end
    local now       = get_time_elapsed()
    vl("[%s] Cleaning up unused script_zones""", """    if GUI_PinOpts and GUI_PinOpts:IsShown() then
        -- don't do cleanup while player is editing pin
        return
    end
    local now       = get_time_elapsed()
    vl("[%s] Cleaning up unused script_zones""")
# old saves may hold temporary auto-tag pins; they are removed once after load
d.func("temp_pin_cleanup", """function temp_pin_cleanup()
    local temporary = {}
    for k,v in pairs(pins) do
        if v.cleanup then temporary[#temporary+1] = k end
    end
    for i=1,#temporary do
        do_paw_action("pn_del",nil,nil,{syscall=true,id=temporary[i]})
    end
end""")
d.func("set_pin_persistence")
d.func("set_pingspot_persistence", """function set_pingspot_persistence(id,onoff)
    if not (id and script_zones[id]) then return end
    if onoff or (onoff == nil) then
        script_zones[id].cleanup = nil
        dl("Temporary marker %s given persistence, it will not be subject to cleanup",id)
    else
        script_zones[id].cleanup = 0
        dl("Persistent marker %s flagged as unused, it will be subject to cleanup",id)
        script_zone_changed = true
    end
    return true
end""")
d.func("ping_cleanup")
d.func("ping_area_around")
d.func("clear_nearby_pins")
d.func("pos_to_string")
d.sub("""        if hud_pin_objs[id] then
            vl("Removing pin %s from HUD",id)
            get_hud():RemoveDialogToRender(hud_pin_objs[id])
            hud_pin_objs[id] = nil
        end
""")
d.sub("""    if not is_empty(hud_pin_objs) then
        for k,v in pairs(hud_pin_objs) do
            if wipe_all or not (pins[k] and pins[k].locked) then
                vl("Hiding HUD pin for %s",k)
                get_hud():RemoveDialogToRender(hud_pin_objs[k])
                hud_pin_objs[k] = nil
            end
        end
    end
""")
d.func("func_hud_vis_on")
d.func("func_hud_vis_off")

d.sub("""    add_context_option(property_ui,"mping",maptbl)
""")
d.sub("""                if pins[id].hud then
                    add_context_option(property_ui,"hud_vis_off",maptbl)
                else
                    add_context_option(property_ui,"hud_vis_on",maptbl)
                end
""")
d.sub("""        add_context_option(property_ui,"pn_clr",maptbl)
""")
d.func("show_smarts")
d.func("cartography_mode")
d.func("drop_quick_pin")
d.func("get_target_spot")
d.func("wp_target_obj")
for name in ("get_smart_target_type", "get_smart_icon_for_obj", "pin_target_obj", "create_smart_pin",
             "autotag_target", "faction_body_icon", "local_set_name", "local_icon_name",
             "notify_icon_change", "icon_cycle", "set_cycle", "cycle_items",
             "marker_hint_shown", "marker_dist_shown"):
    d.func(name)
d.func("cycle_icons", """function cycle_icons(cycle_dir)
    if type(cycle_dir) ~= "number" then return end
    local setdata = pawdata.curr_set_data
    local next_ind = roll_value(pawdata.curr_ico_ind + cycle_dir,1,setdata.inum)
    get_active_icon(next_ind)
    play_ui_sound(snd_cycle_blip)
end""")
d.func("cycle_sets", """function cycle_sets(cycle_dir)
    if type(cycle_dir) ~= "number" then return end
    local next_ind = roll_value(pawdata.curr_set_ind + cycle_dir,1,#set_index)
    active_set(next_ind)
    play_ui_sound(snd_cycle_blip)
end""")

# settings and update loop
d.func("mcm_reload_general_settings")
d.func("mcm_reload_keybind_table")
d.func("mcm_reload_keybind_settings")
d.func("mcm_reload_pin_settings")
d.func("mcm_reload_reticle_settings")
d.func("on_option_change", """local function load_mcm_default(key)
    return load_mcm("pawgen/"..key, catsy_paw_mcm.defaults[key])
end

function on_option_change()
    language    = ui_options.curr_localization()
    debuglogs   = load_mcm_default("debuglogs")
    verbose     = debuglogs
    use_ui_snd  = load_mcm_default("uisound")
    wp_clear_dist       = tonumber(load_mcm_default("wp_clear_dist")) or catsy_paw_mcm.defaults.wp_clear_dist
    enable_wp_proxcheck = wp_clear_dist > 0
    if ui_mcm and load_mcm_default("wipe_all") then
        ui_mcm.set("pdax/pawsys/pawgen/wipe_all", false)
        dl("MCM: Wiping all pin data per player request")
        for _,label in pairs(map_labels) do
            label.box:Show(false)
        end
        map_labels = {}
        func_pn_clr({wipe_all=true})
    end
    if db.actor then
        unsquish_ratio  = (device().height / device().width) / (768 / 1024)
    end
end

-- the icon set and icon last picked in the pin window are kept in the save
local function restore_active_set()
    local setdata = icon_sets[pawdata.curr_set_name] or icon_sets["pins"]
    local icon = pawdata.curr_ico_name
    if icon and setdata.ri[root_patch_name(icon)] then
        setdata.active_icon = icon
    end
    active_set(setdata.i)
end""")
d.func("load_active_icoset_data")
d.func("update_mcm_icoset_data")
d.func("tick", """function tick()
    if not paw_enabled then
        UnregisterScriptCallback("actor_on_update",actor_on_update)
        return
    end
    local now = time_global()
    if enable_wp_proxcheck and waypoint_active and (next_wp_proxcheck <= now) then
        next_wp_proxcheck = get_next_check(wp_proxcheck_interval)
        check_waypoint_proximity(placed_waypoint and placed_waypoint.id)
    end
    if (next_gc_check <= now) then
        next_gc_check = get_next_check(garbcollect_interval)
        if script_zone_changed or right_clicked then
            script_zone_cleanup()
        end
    end
end""")
d.func("paw_welcome_message")

# waypoint window: HUD checkbox kept hidden, UI Rework's patch moves it by name
d.sub("""    self.check_wphud:SetCheck(wp_hud_icon_enabled)
""", """    -- hidden, not removed: "UI Rework G.A.M.M.A. Style" repositions this control by name
    self.check_wphud:Show(false)
""")
d.sub("""    setup_checkbox( "wphud",            15,     178,     ts("ui_mcm_pawsys_pawgen_wp_hud_icon_enabled"), wp_hud_icon_enabled )
""", """    setup_checkbox( "wphud",            15,     178,     "", false )
""")
d.sub("""
    wp_hud_icon_enabled = true
    self.check_wphud:SetCheck(true)
""")
d.sub("""    local new_hudstate = self.check_wphud:GetCheck()
    if new_hudstate and not wp_hud_icon_enabled then
        wp_hud_icon_enabled = true
        show_hud_waypoint()
    elseif wp_hud_icon_enabled and not new_hudstate then
        wp_hud_icon_enabled = false
        hide_hud_waypoint()
    end

""")

# pin window: same for the HUD and auto-tag persistence checkboxes
d.sub("""        psw_sidebar_state   = false
        show_indicator(false)
""", """        psw_sidebar_state   = false
""")
d.sub("""        ["check_pers"]  = true,
        ["check_hud"]   = true,
""")
d.sub("""    setup_checkbox( "pers",     5,      60,     pers_txt )
    setup_checkbox( "hud",      5,      85,     hud_txt )
    setup_checkbox( "text",     5,      110,    label_txt )
    setup_checkbox( "lock",     5,      135,    lock_txt )
    setup_checkbox( "argb",     5,      160,    argb_txt )
""", """    setup_checkbox( "pers",     5,      135,    "" )
    setup_checkbox( "hud",      5,      160,    "" )
    setup_checkbox( "text",     5,      60,     label_txt )
    setup_checkbox( "lock",     5,      85,     lock_txt )
    setup_checkbox( "argb",     5,      110,    argb_txt )
    -- hidden, not removed: "UI Rework G.A.M.M.A. Style" repositions these controls by name
    self.check_pers:Show(false)
    self.check_hud:Show(false)
""")
d.sub("""    local hud_txt   = ts("ui_mcm_pawsys_pawmenu_hud_vis_on")
    local pers_txt  = ts("ui_mcm_pawsys_pawmenu_persistent")
""")
d.sub("""    widget_custom_pos     = { x= 141,  y= 46 }

""")
d.sub("""        self.check_pers:Enable(not self.locked)
""")
d.sub("""        self.check_hud:Enable(not self.locked)
""")
d.sub("""    set_pin_persistence(id, self.check_pers:GetCheck())
""")
d.sub("""    pins[id].hud = self.check_hud:GetCheck()
    if pins[id].hud then
        show_hud_pin(id)
    else
        hide_hud_pin(id)
    end
    vl("UIPinSettingsWnd:OnAccept: show_hud is %s",pins[id].hud)

""")
d.func("UIPinSettingsWnd:BackupTempSettings")

# icon picker: only ever exists while the pin window is open
d.span("function UIPAWIndicator:__init(settings_mode,anchor) super()", "function UIPAWIndicator:__finalize()",
       """function UIPAWIndicator:__init(anchor) super()
    self.anchor = anchor
    self.theme = hud_themes["pin_sidebar"]
    self:InitControls()
    self:DrawIndicator(self.theme)
    self:InitCallBacks()
    get_hud():AddDialogToRender(self)
end


""")
d.sub("    self.pda_active = item_device.is_pda_active()\n")
d.span("function UIPAWIndicator:BackupRestoreSettings(restore)", "function UIPAWIndicator:Destroy()", "")
d.span("function UIPAWIndicator:actor_on_net_destroy()", "function UIPAWIndicator:IconPrev()",
       """function UIPAWIndicator:actor_on_net_destroy()
    get_hud():RemoveDialogToRender(self)
end


""")
d.sub("cycle_icons(-1,false)", "cycle_icons(-1)")
d.sub("cycle_icons(1,false)", "cycle_icons(1)")
d.sub("cycle_sets(-1,false)", "cycle_sets(-1)")
d.sub("cycle_sets(1,false)", "cycle_sets(1)")
d.sub("        local mwi           = \"mwi_\"\n")
d.sub("""        self[mwi..icoset_arg]   = xml:InitStatic("mwheel_ind",self.dialog)
""")
d.sub("""    setwndpos(          self.mwi_icon,  145,        8 )
    setwndpos(          self.mwi_set,   104,        131 )

""")
d.sub("""    --================================================================--

    self.icoset_controls:Show(self.settings_mode)
""")
d.sub("""    local pos = theme.pos
    if widget_use_custom_pos then pos = widget_custom_pos end
    local xml = CScriptXmlInit()
    xml:ParseFile(theme.file)""", """    local pos = theme.pos
    local xml = CScriptXmlInit()
    xml:ParseFile(theme.file)""")
d.sub("""        if self.settings_mode then
            self.box_text:SetWndPos(vector2():set(0,0))
            self.box_text:SetTextAlignment(1)
            self.box_text2:SetWndPos(vector2():set(0,0))
            self.box_text2:SetTextAlignment(1)
            self:InitIcosetControls()
        end
""", """        self.box_text:SetWndPos(vector2():set(0,0))
        self.box_text:SetTextAlignment(1)
        self.box_text2:SetWndPos(vector2():set(0,0))
        self.box_text2:SetTextAlignment(1)
        self:InitIcosetControls()
""")
d.span("function UIPAWIndicator:Update(force)", "--[[    WAYPOINT AND PIN HUD ICONS",
       """function UIPAWIndicator:Update()
    CUIScriptWnd.Update(self)

    widget_active = psw_sidebar_state and pin_window_is_open() and true or false
    self.dialog:Show(widget_active)
    if not widget_active then return end

    local acticon = pawdata.curr_ico_name
    if (self.icon_curr ~= acticon) or (self.set_curr ~= pawdata.curr_set_name) then
        self.set_curr = pawdata.curr_set_name
        self.icon_curr = acticon
        self.box_curr:InitTexture(texture_for_icon(self.icon_curr))
        self.box_prev:InitTexture(texture_for_icon(get_prev_icon()))
        self.box_next:InitTexture(texture_for_icon(get_next_icon()))
        self.box_text:SetText(ts("ui_mcm_lst_pawsys_pg_"..self.set_curr))
        self.box_text2:SetText(ts("ui_mcm_lst_"..self.icon_curr))
    end
end


function reset_indicator(anchor)
    if GUI_PinInd then
        GUI_PinInd:Destroy()
        GUI_PinInd = nil
    end
    if anchor then
        GUI_PinInd = UIPAWIndicator(anchor)
    end
end


-- ======================================================================
""")
d.sub("    reset_indicator(true,self.dialog)", "    reset_indicator(self.dialog)")
d.sub("""    if GUI_PinInd then
        GUI_PinInd:SettingsMode(false)
    end
    reset_indicator()
    destroy_pin_window()""", """    reset_indicator()
    destroy_pin_window()""")

# everything between the icon picker and the callbacks was HUD markers and the reticle
d.span("--[[    WAYPOINT AND PIN HUD ICONS", "--  TASK FUNCTORS", """--[[    HELPERS
-- ====================================================================]]
function unsquish_aspect(element)
    if not element then return end
    local w = element:GetWidth()
    local h = element:GetHeight()
    element:SetWndSize(vector2():set(w * unsquish_ratio, h))
end

-- ======================================================================
""")

# callbacks
d.span("function update_hud_on_show_hide()", "function on_map_right_click(property_ui, map_table)",
       """local function mod_key_pressed(code)
    return ui_mcm and ui_mcm.get_mod_key(code)
end


""")
d.func("load_state", """function load_state(data)
    local ps = data.pawsys
    local pd = data.pawdata
    if ps then
        placed_waypoint = ps.current_waypoint
        last_waypoint = ps.last_waypoint
        waypoint_is_scriptzone = ps.is_scriptzone
        custom_name = ps.custom_name
        custom_desc = ps.custom_desc
        pins = ps.pins or pins
        if placed_waypoint then waypoint_active = true end
    end
    if pd and pd.valid then
        pawdata = pd
        pins = pawdata.pins or pins
        pawdata.pins = pins
    else
        dl("load_state: pawdata not found, initializing")
        local setdata = icon_sets["pins"]
        pawdata.curr_set_name = "pins"
        pawdata.curr_set_data = setdata
        pawdata.curr_set_ind = setdata.i
        pawdata.curr_ico_name = setdata.active_icon
        pawdata.curr_ico_ind = setdata.ri[root_patch_name(setdata.active_icon)]
    end
    for k,v in pairs(pins) do
        v.label = nil
    end
end""")
d.sub("    update_mcm_icoset_data()\n    dl(\"save_state: Cleaning up", "    dl(\"save_state: Cleaning up")
d.span("    if uninstall_paw then", '    dl("save_state: Saving waypoint and config data")')
d.sub("""    data.pawsys.dynamic_faves       = dynamic_faves
    data.pawsys.welcome_msg_shown   = welcome_msg_shown
""")
d.func("actor_on_first_update", """function actor_on_first_update()
    on_option_change()
    if not paw_enabled then
        UnregisterScriptCallback("actor_on_update",actor_on_update)
        return
    end
    temp_pin_cleanup()
    restore_active_set()
    show_all_pins(true)
end""")
d.func("on_loading_screen_dismissed", """function on_loading_screen_dismissed()
    if not (paw_enabled and waypoint_active and placed_waypoint) then return end
    local se_obj = alife_object(placed_waypoint.id)
    if not se_obj then return end
    local savelast = last_waypoint
    do_paw_action("wp_mov",se_obj)
    last_waypoint = savelast
end""")
d.func("actor_on_net_destroy", """function actor_on_net_destroy()
    script_zone_cleanup(true)
    reset_indicator()
end""")
d.func("on_mouse_wheel")
d.func("actor_on_stash_create")
d.func("actor_on_stash_remove")
CALLBACKS = ("actor_on_update", "actor_on_net_destroy", "actor_on_first_update",
             "on_loading_screen_dismissed", "load_state", "save_state", "map_spot_menu_add_property",
             "map_spot_menu_property_clicked", "on_map_right_click")


def callback_list(verb):
    lines = [f'    {verb}("{n}",{n})' for n in CALLBACKS]
    lines += [f'    {verb}("monster_on_death_callback",npc_on_death_callback)',
              f'    {verb}("npc_on_death_callback",npc_on_death_callback)']
    return "\n".join(lines)


d.func("unregister_all_callbacks",
       "function unregister_all_callbacks()\n" + callback_list("UnregisterScriptCallback") + "\nend")
d.func("register_all_callbacks",
       "function register_all_callbacks()\n" + callback_list("RegisterScriptCallback") + "\nend")

# file data load
d.sub("    current_ico_max = ind\n")
d.sub("    current_set_max = ind\n")
d.sub("    catsy_paw_mcm.icon_sets = icon_sets\n")
d.sub("""    local load_set_curr = axr_main.config:r_value("mcm", "pawsys/pawpins/pin_icon_group", {val=0}) or "pins"
    local load_pin_curr = axr_main.config:r_value("mcm", "pawsys/pawpins/poi_icon_"..load_set_curr, {val=0})

""")
d.sub("""if not load_file_data() then
    disable_mcm_updates = true
    load_failed""", """if not load_file_data() then
    load_failed""")

d.span("function valid_bind(kb)", "function valid_pda(feature)", "")
a = d.text.rfind("--[[", 0, d.text.index("function valid_pda(feature)"))
if d.text.find("]]", a) == -1 or d.text.find("]]", a) > d.text.index("function valid_pda(feature)"):
    d.text = d.text[:a] + d.text[a + 4:]  # the removed block's opening marker
d.func("feature_valid_in_mode", """function feature_valid_in_mode(mode)
    --  0: disabled | above 0: shown | below 0: only with debug logging
    return mode > 0 or (mode < 0 and debuglogs)
end""")
d.span("function UIPAWIndicator:Reset(theme)", "function UIPAWIndicator:Destroy()", "") if "function UIPAWIndicator:Reset(theme)" in d.text else None
d.func("UIPAWIndicator:SetTheme") if "UIPAWIndicator:SetTheme(" in d.text else None

d.sub('vl("add_context_option \\"%s\\" | cart_mode is %s",act,cart_mode)', 'vl("add_context_option \\"%s\\"",act)')
d.sub("""        if not pinsettings_killswitch then
            GUI_PinOpts = UIPinSettingsWnd(id,args)
        end
""", """        GUI_PinOpts = UIPinSettingsWnd(id,args)
""")

d.sub("local default_id            = 15797", """local using_modded_exes = utils_catspaw_common.using_modded_exes
local default_id            = 15797""")
d.sub("""        pawdata.curr_ico_ind = setdata.ri[root_patch_name(setdata.active_icon)]
    end
    for k,v in pairs(pins) do""", """        pawdata.curr_ico_ind = setdata.ri[root_patch_name(setdata.active_icon)]
        pawdata.pins = pins -- a save with pins but no pawdata would otherwise lose them on the next save
    end
    for k,v in pairs(pins) do""")

# ---------------------------------------------------------------------------
# fixes for bugs of the original (docs/reviews)
# ---------------------------------------------------------------------------
# removing the waypoint must not release a map point that a pin holds
d.sub("""        set_pingspot_persistence(id,false)
    end
    waypoint_active     = false
""", """        if not pins[id] then
            set_pingspot_persistence(id,false)
        end
    end
    waypoint_active     = false
""")
# release the empty-map point the waypoint leaves (the original tested the new point, behind a flag never set)
d.sub("""        if waypoint_is_scriptzone and not pins[id] then
            vl("Deregistering script zone %s", id)
            deregister_script_zone(id)
        end
""", """        local old = get_current_waypoint()
        if old and not pins[old] then
            set_pingspot_persistence(old,false)
        end
""")
# deleting pins: keep the point under the waypoint, release the others
d.sub("if script_zones and script_zones[id] then", "if script_zones[id] and not is_current_waypoint(id) then")
d.sub("if remove_all_mapspots then\n                remove_all_mapspots(k)",
      "if remove_all_mapspots and not is_current_waypoint(k) then\n                remove_all_mapspots(k)")
d.sub("""            pins[k] = nil
""", """            pins[k] = nil
            if script_zones[k] and not is_current_waypoint(k) then
                deregister_script_zone(k)
            end
""")
# remember our own marker objects across saves so they can still be released
d.sub("local script_zones  = {}", "local script_zones  = {}\nlocal saved_zones   = nil")
d.sub("""        pins = ps.pins or pins
        if placed_waypoint""", """        pins = ps.pins or pins
        saved_zones = ps.zones
        if placed_waypoint""")
d.sub("""    data.pawsys.pins = pins
""", """    data.pawsys.pins = pins

    local zones = {}
    for id,v in pairs(script_zones) do
        if not v.cleanup then zones[#zones+1] = id end
    end
    data.pawsys.zones = zones
""")
d.sub("function actor_on_first_update()", """local function restore_script_zones()
    for _,id in ipairs(saved_zones or {}) do
        local se_obj = alife_object(id)
        if se_obj and se_obj:section_name() == "script_zone" then
            script_zones[id] = { id = id, pos = se_obj.position, created = get_time_elapsed() }
            if not (pins[id] or is_current_waypoint(id)) then
                set_pingspot_persistence(id,false)
            end
        end
    end
    saved_zones = nil
end

function actor_on_first_update()""")
d.sub("    temp_pin_cleanup()\n    restore_active_set()", "    restore_script_zones()\n    temp_pin_cleanup()\n    restore_active_set()")
# the pinned NPC can die while its window is open
d.sub("""    if not self.init_done then return end
    if time_global() < self.next_update then return end
    self.next_update = time_global() + 10

    CUIScriptWnd.Update(self)
    
    self.hint       = nil""", """    if not self.init_done then return end
    if not pins[self.pin_id] then
        self:Close()
        return
    end
    if time_global() < self.next_update then return end
    self.next_update = time_global() + 10

    CUIScriptWnd.Update(self)
    
    self.hint       = nil""")
d.sub("""    icon = icon or pawdata.curr_ico_name
    pins[self.pin_id].text""", """    if not pins[self.pin_id] then return end
    icon = icon or pawdata.curr_ico_name
    pins[self.pin_id].text""")
d.sub("""    dl("UIPinSettingsWnd:OnAccept - applying changes to Pin %s",id)
""", """    dl("UIPinSettingsWnd:OnAccept - applying changes to Pin %s",id)
    if not pins[id] then
        self:Close()
        return
    end
""")
# one registration per opened window was never removed
d.sub("""function UIPAWIndicator:Destroy()
""", """function UIPAWIndicator:Destroy()
    UnregisterScriptCallback("actor_on_net_destroy", self)
""")

# renaming a pin must rebuild its label (the original tested a variable that is never set)
d.sub("if map_labels[id] and new_name then", "if map_labels[id] and has_new_text then")
# an icon may lack a level map or minimap spot
d.sub("pmspot:SetTextureColor(GetARGB(clr.a, clr.r, clr.g, clr.b))",
      "if pmspot then pmspot:SetTextureColor(GetARGB(clr.a, clr.r, clr.g, clr.b)) end")
d.sub("mmspot:SetTextureColor(GetARGB(clr.a, clr.r, clr.g, clr.b))",
      "if mmspot then mmspot:SetTextureColor(GetARGB(clr.a, clr.r, clr.g, clr.b)) end")
# unticking custom colours: re-add the spot so it gets its own colour back
d.sub("""    pins[id].custom_colors = self.cust_argb
""", """    local had_colors = pins[id].custom_colors
    pins[id].custom_colors = self.cust_argb
    if had_colors and not self.cust_argb then
        change_mapspot(get_tooltip_for_pin(id),id,pins[id].icon)
    end
""")
# waypoint window Reset: show the real default, not the saved custom text
d.sub("""    custom_desc = nil
    self.wpname:SetText""", """    custom_desc = nil
    self.def_wpname = ts("st_paw_placed_waypoint")..": "..(placed_waypoint and placed_waypoint.name or "")
    self.def_wpdesc = ts("st_paw_proceed")
    self.wpname:SetText""")

main = re.sub(r"\n{4,}", "\n\n\n", d.text)
write("scripts/tasks_placeable_waypoints.script", main)

# ---------------------------------------------------------------------------
# context menu: drop removed actions, make the former cartography-only ones always visible
# ---------------------------------------------------------------------------
m = Doc(read("configs/scripts/paw/menu_actions.ltx"))
m.span("[mping]", "[wp_set]", "")
m.span("[hud_vis_on]", "[show_all_pins]", "")
m.span(";[cm_dbg]", ";[cm_dbg]", "") if False else None
a = m.text.index("[pn_clr]")
a = m.text.rfind("\n", 0, a) + 1
tail_pn_clr = """[pn_clr]
; No menu entry: kept for the "wipe all" MCM option
mode        = 0
enable      = true
text        = ui_mcm_pawsys_pawmenu_pn_clr
act         = pn_clr
func 		= tasks_placeable_waypoints.func_pn_clr
"""
m.text = m.text[:a] + tail_pn_clr
m.text, n = re.subn(r"(?m)^(mode\s*=\s*)2\s*$", r"\g<1>4", m.text)
assert n >= 4, n
write("configs/scripts/paw/menu_actions.ltx", m.text)

# ---------------------------------------------------------------------------
# files copied unchanged
# ---------------------------------------------------------------------------
KEEP = [
    "scripts/utils_catspaw_common.script",
    "scripts/utils_catspaw_text.script",
    "scripts/modxml_map_spots_paw.script",
    "configs/misc/task/tm_placeable_waypoints.ltx",
    "configs/scripts/paw/*.ltx",
    "configs/ui/map_spots_milpda.xml",
    "configs/ui/map_spots_paw*.xml",
    "configs/ui/paw_input_window.xml",
    "configs/ui/paw_ui_elements.xml",
    "configs/ui/textures_descr/ui_catsy_paw_texd.xml",
    "sounds/catspaw/paw_blip.ogg",
    "sounds/catspaw/paw_pin.ogg",
    "textures/ui/paw/mcm_screenpos_preview.dds",  # holds ui_paw_emptytex
    "textures/ui/paw/paw_hud_assets.dds",
    "textures/ui/paw/ui_icons_paw.dds",
    "textures/ui/paw/ui_icons_paw_body_marks.dds",
]
for pattern in KEEP:
    files = sorted(SRC.glob(pattern))
    assert files, pattern
    for f in files:
        rel = f.relative_to(SRC)
        if rel.as_posix() == "configs/scripts/paw/menu_actions.ltx":
            continue
        (OUT / rel).parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(f, OUT / rel)

# strings: only those of kept features, same ids in both languages
DROP = re.compile(r"^(encyclopedia_|ui_mcm_themes|ui_mcm_paw_|ui_mcm_pawsys_(pawret|pawbinds|pawhud|pawpins)"
                  r"|ui_mcm_pawsys_pawgen_(?!(wp_clear_dist|wipe_all|debuglogs)(_desc)?$))")
BLOCK = re.compile(r'<string\s+id\s*=\s*"([^"]+)"\s*>.*?</string>', re.S)
tables = {}
for lang in ("eng", "rus"):
    text = read(f"configs/text/{lang}/catsy_waypoints.xml")
    tables[lang] = {m.group(1): m.group(0) for m in BLOCK.finditer(text) if not DROP.match(m.group(1))}
shared = [k for k in tables["eng"] if k in tables["rus"]]
print("strings kept", len(shared), "one language only:", sorted(set(tables["eng"]) ^ set(tables["rus"])))
for lang in tables:
    body = "".join(f"\t{tables[lang][k]}\n" for k in shared)
    write(f"configs/text/{lang}/catsy_waypoints.xml",
          f'<?xml version="1.0" encoding="windows-1251"?>\n<!-- Strings by Catspaw, pruned for Waypoint and Map Pins -->\n<string_table>\n{body}</string_table>\n')
print("ok")
