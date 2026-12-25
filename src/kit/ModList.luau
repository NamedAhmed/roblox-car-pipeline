-- Everything a car can wear, as rows. One row = one thing you can change: the server checks it, the client draws it and the panel shows it from here.
-- To add a part: draw it in tools/mods_parts.py, run tools/bring_mods.py, add one line to `choices` of its row below (or a new row).
local C, M = Color3.fromRGB, Enum.Material
local List = {}

List.colours = {
	{ "White", C(236, 236, 230) }, { "Silver", C(158, 163, 168) }, { "Gunmetal", C(62, 67, 73) }, { "Black", C(12, 13, 15) },
	{ "Red", C(150, 12, 14) }, { "Wine", C(74, 10, 20) }, { "Orange", C(206, 74, 10) }, { "Yellow", C(222, 164, 10) },
	{ "Racing green", C(12, 54, 32) }, { "Sea blue", C(18, 64, 150) }, { "Midnight", C(10, 20, 52) }, { "Sand", C(168, 146, 112) },
}
-- Paint finishes. The first one is how the body came.
List.finishes = {
	Metallic = {}, Gloss = { surface = "paint", shine = .2 }, Matte = { surface = "plastic", shine = 0 },
}
-- What each mesh of a part is made of: surface = one of tools/surfaces.py, material = what is used when that is missing. Meshes are named after these. `from` = the row whose colour it takes. far = still drawn far away
List.materials = {
	Paint = { paint = true, far = true },
	Rim = { surface = "satin", material = M.Metal, shine = .12, colour = C(150, 152, 155), far = true, from = "RimColour" },
	Rubber = { surface = "rubber", material = M.Rubber, colour = C(24, 24, 25), far = true },
	Polish = { material = M.Metal, shine = .45, colour = C(200, 202, 206) },
	Steel = { surface = "steel", material = M.Metal, shine = .1, colour = C(118, 120, 124) },
	Dark = { surface = "plastic", material = M.SmoothPlastic, colour = C(19, 19, 20) },
	Carbon = { surface = "carbon", material = M.SmoothPlastic, shine = .08, colour = C(26, 27, 29), far = true },
	Caliper = { surface = "satin", material = M.SmoothPlastic, shine = .06, colour = C(70, 71, 74), from = "CaliperColour" },
	Hook = { surface = "satin", material = M.Metal, shine = .1, colour = C(168, 22, 18) },
	Plate = { material = M.SmoothPlastic, colour = C(232, 232, 226) },
	Lamp = { material = M.Glass, shine = .2, colour = C(255, 244, 214) },
}
-- How a part fits its slot. ref: the size it was drawn at. The part stretches along the car's width, length or height by slot / ref, and evenly in what is not named.
-- on: the moving part it rides on when the car has it. two: a second one turned round for the other side.
List.slots = {
	Spoiler = { ref = { width = 4.6 }, on = "Boot" }, Lip = { ref = { width = 4.7 }, on = "BumperF" }, Skirts = { ref = { length = 6.2, tall = .52 }, two = true },
	Diffuser = { ref = { width = 2.8 }, on = "BumperR" }, Tips = { ref = {}, two = true, mirror = true, on = "BumperR" }, Scoop = { ref = {}, on = "Bonnet" },
	Rack = { ref = { width = 3.8, length = 3.4 } }, Lamps = { ref = { width = 2.6 } }, Bull = { ref = { width = 3.6 }, on = "BumperF" }, Hook = { ref = {}, on = "BumperF" }, Plate = { ref = {}, on = "BumperR" },
}

-- Driving upgrades add up here, then become attributes (see List.tune)
local function up(key, per) return function(t, v) t[key] *= 1 + per * v end end
local steps = { 0, 1, 2, 3 }
-- kind: colour, choice, level (0 to 3), slider. choices: { id, part = folder in CarMods }. slot = where it goes. tune(t, value) = what it does to driving.
List.rows = {
	{ key = "Paint", tab = "Paint", kind = "colour" },
	{ key = "Finish", tab = "Finish", kind = "choice", choices = { { "Metallic" }, { "Gloss" }, { "Matte" } } },
	{ key = "Tint", tab = "Glass", kind = "choice", choices = { { "Clear" }, { "Light", glass = .5 }, { "Dark", glass = .28 }, { "Limo", glass = .08 } } },
	{ key = "Rims", tab = "Rims", kind = "choice", wheel = true, choices = { { "Stock" }, { "Eight", part = "Rim1" }, { "Five", part = "Rim2" }, { "Mesh", part = "Rim3" }, { "Deep", part = "Rim4" } } },
	{ key = "RimColour", tab = "Rims", label = "Rim colour", kind = "colour" },
	{ key = "CaliperColour", tab = "Rims", label = "Calipers", kind = "colour" },
	{ key = "Spoiler", tab = "Spoiler", kind = "choice", slot = "Spoiler", choices = { { "None" }, { "Duck", part = "Spoiler1" }, { "Low", part = "Spoiler2" }, { "Race", part = "Spoiler3" } } },
	{ key = "Lip", tab = "Parts", label = "Front lip", kind = "choice", slot = "Lip", choices = { { "None" }, { "Fitted", part = "Lip" } } },
	{ key = "Skirts", tab = "Parts", label = "Skirts", kind = "choice", slot = "Skirts", choices = { { "None" }, { "Fitted", part = "Skirt" } } },
	{ key = "Diffuser", tab = "Parts", label = "Diffuser", kind = "choice", slot = "Diffuser", choices = { { "None" }, { "Fitted", part = "Diffuser" } } },
	{ key = "Scoop", tab = "Parts", label = "Bonnet scoop", kind = "choice", slot = "Scoop", choices = { { "None" }, { "Fitted", part = "Scoop" } } },
	{ key = "Bull", tab = "Parts", label = "Bull bar", kind = "choice", slot = "Bull", choices = { { "None" }, { "Fitted", part = "Bull" } } },
	{ key = "Hook", tab = "Parts", label = "Tow hook", kind = "choice", slot = "Hook", choices = { { "None" }, { "Fitted", part = "Hook" } } },
	{ key = "Rack", tab = "Parts", label = "Roof rack", kind = "choice", slot = "Rack", choices = { { "None" }, { "Fitted", part = "Rack" } } },
	{ key = "Lamps", tab = "Parts", label = "Roof lamps", kind = "choice", slot = "Lamps", choices = { { "None" }, { "Fitted", part = "Lamps" } } },
	{ key = "Plate", tab = "Parts", label = "Number plate", kind = "choice", slot = "Plate", choices = { { "None" }, { "Fitted", part = "Plate" } } },
	-- from here down: drawn by systems/Extras, heard through systems/Sound
	{ key = "Stripes", tab = "Stripes", kind = "choice", choices = { { "None" }, { "Twin", skin = "Twin" }, { "Single", skin = "Single" }, { "Sides", skin = "Sides" } } },
	{ key = "StripeColour", tab = "Stripes", kind = "colour" },
	{ key = "Tips", tab = "Exhaust", label = "Tips", kind = "choice", slot = "Tips", choices = { { "None" }, { "Fitted", part = "Tip" } } },
	{ key = "Exhaust", tab = "Exhaust", kind = "choice", choices = { { "Stock" }, { "Quiet", open = -.3 }, { "Sport", open = .2 }, { "Open", open = .45 } } },
	{ key = "Backfire", tab = "Exhaust", kind = "choice", choices = { { "As built" }, { "Off", pops = false }, { "Crackle", pops = true }, { "Flames", pops = true, flame = true } } },
	{ key = "Horn", tab = "Exhaust", label = "Horn", kind = "choice", choices = { { "Horn" }, { "Deep horn", pitch = .6 }, { "High horn", pitch = 1.35 }, { "Toy horn", pitch = 1.9 } } },
	{ key = "Heads", tab = "Lights", kind = "choice", choices = { { "Factory" }, { "Warm", light = C(255, 206, 140) }, { "White", light = C(240, 246, 255) }, { "Blue", light = C(170, 205, 255) }, { "Yellow", light = C(255, 214, 70) } } },
	{ key = "Under", tab = "Lights", label = "Underglow", kind = "choice", choices = { { "No underglow" }, { "Red", light = C(255, 40, 30) }, { "Green", light = C(40, 255, 110) }, { "Blue glow", light = C(40, 110, 255) }, { "Violet", light = C(170, 60, 255) } } },
	{ key = "Smoke", tab = "Lights", label = "Tyre smoke", kind = "choice", choices = { { "Grey smoke" }, { "Red smoke", smoke = C(215, 70, 60) }, { "Blue smoke", smoke = C(80, 130, 230) }, { "Green smoke", smoke = C(90, 200, 110) }, { "Black smoke", smoke = C(45, 45, 48) } } },
	{ key = "Cabin", tab = "Cabin", kind = "choice", choices = { { "As built" }, { "Race" }, { "Sport" }, { "Classic" }, { "Lounge" }, { "Utility" } } },
	{ key = "CabinColour", tab = "Cabin", label = "Seats", kind = "colour" },
	{ key = "Height", tab = "Stance", label = "Height", kind = "slider", from = -5, to = 6, step = .5, unit = "cm", tune = function(t, v) t.ride += v / 100 end },
	{ key = "Camber", tab = "Stance", label = "Camber", kind = "slider", from = 0, to = 9, step = .5, unit = "°", tune = function(t, v) t.grip *= 1 + .012 * v - .003 * v * v end }, -- about 2 degrees is best
	{ key = "Engine", tab = "Power", kind = "level", tune = up("power", .08) },
	{ key = "Turbo", tab = "Power", kind = "choice", choices = { { "No turbo" }, { "Turbo", turbo = true } }, tune = function(t) t.power *= 1.1 end },
	{ key = "Brakes", tab = "Power", kind = "level", tune = up("brakes", .1) },
	{ key = "Aero", tab = "Power", kind = "level", tune = function(t, v) t.drag *= 1 - .05 * v t.grip *= 1 + .01 * v end },
	{ key = "Nitrous", tab = "Power", kind = "level", tune = up("boost", .12) },
	{ key = "Tyres", tab = "Power", kind = "level", tune = up("grip", .05) },
	{ key = "Suspension", tab = "Power", kind = "level", tune = up("stiff", .16) },
}
List.byKey, List.tabs = {}, {}
for _, r in List.rows do
	List.byKey[r.key] = r
	r.name = r.key == "Paint" and "Paint" or "Mod_" .. r.key -- the car attribute that holds it
	r.label = r.label or r.key
	if r.kind == "choice" then
		r.stock, r.byId = r.choices[1][1], {}
		for _, c in r.choices do r.byId[c[1]] = c end
	elseif r.kind == "slider" or r.kind == "level" then r.stock = 0 r.steps = r.kind == "level" and steps or nil end
	if not table.find(List.tabs, r.tab) then table.insert(List.tabs, r.tab) end
end

-- a value from anywhere, made safe. nil = stock, false = refused
function List.clean(row, v)
	if v == nil or v == row.stock then return nil end
	if row.kind == "colour" then
		if typeof(v) ~= "Color3" then return false end
		local r, g, b = v.R, v.G, v.B
		if r ~= r or g ~= g or b ~= b then return false end
		return Color3.new(math.clamp(r, 0, 1), math.clamp(g, 0, 1), math.clamp(b, 0, 1))
	elseif row.kind == "choice" then return row.byId[v] and v or false
	end
	if type(v) ~= "number" or v ~= v then return false end
	if row.kind == "level" then v = math.clamp(math.round(v), 0, 3) else v = math.clamp(math.round(v / row.step) * row.step, row.from, row.to) end
	return v ~= 0 and v or nil
end

-- a table of choices to driving numbers, and the Root attributes they travel in (read by Sim.modded)
function List.tune(set)
	local t = { power = 1, grip = 1, brakes = 1, ride = 0, stiff = 1, boost = 1, drag = 1 }
	for _, r in List.rows do if r.tune and set[r.key] ~= nil then r.tune(t, set[r.key]) end end
	return t, { tuneA = Vector3.new(t.power, t.grip, t.brakes), tuneB = Vector3.new(0, t.ride, t.stiff), tuneC = Vector3.new(t.boost, t.drag, 0) }
end
return List
