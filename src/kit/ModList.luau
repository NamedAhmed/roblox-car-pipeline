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
	Metallic = {}, Gloss = { material = M.SmoothPlastic, shine = .13 }, Matte = { material = M.SmoothPlastic, shine = 0 },
}
-- What each mesh of a part is made of. Meshes are named after these. `from` = the row whose colour it takes. far = still drawn far away
List.materials = {
	Paint = { paint = true, far = true },
	Rim = { material = M.Metal, shine = .12, colour = C(150, 152, 155), far = true },
	Rubber = { material = M.Rubber, colour = C(24, 24, 25), far = true },
	Polish = { material = M.Metal, shine = .45, colour = C(200, 202, 206) },
	Steel = { material = M.Metal, shine = .1, colour = C(118, 120, 124) },
	Dark = { material = M.SmoothPlastic, colour = C(19, 19, 20) },
	Carbon = { material = M.SmoothPlastic, shine = .08, colour = C(26, 27, 29), far = true },
	Caliper = { material = M.SmoothPlastic, shine = .06, colour = C(70, 71, 74) },
}
-- How a part fits its slot. ref: the size it was drawn at. The part stretches along the car's width, length or height by slot / ref, and evenly in what is not named.
-- on: the moving part it rides on when the car has it. two: a second one turned round for the other side.
List.slots = {
	Spoiler = { ref = { width = 4.6 }, on = "Boot" }, Lip = { ref = { width = 4.7 }, on = "BumperF" }, Skirts = { ref = { length = 6.2, tall = .52 }, two = true },
}

-- Driving upgrades add up here, then become attributes (see List.tune)
local function up(key, per) return function(t, v) t[key] *= 1 + per * v end end
local steps = { 0, 1, 2, 3 }
-- kind: colour, choice, level (0 to 3), slider. choices: { id, part = folder in CarMods }. slot = where it goes. tune(t, value) = what it does to driving.
List.rows = {
	{ key = "Paint", tab = "Paint", kind = "colour" },
	{ key = "Finish", tab = "Finish", kind = "choice", choices = { { "Metallic" }, { "Gloss" }, { "Matte" } } },
	{ key = "Tint", tab = "Glass", kind = "choice", choices = { { "Clear" }, { "Light", glass = .5 }, { "Dark", glass = .28 }, { "Limo", glass = .08 } } },
	{ key = "Rims", tab = "Rims", kind = "choice", wheel = true, choices = { { "Stock" }, { "Eight", part = "Rim1" }, { "Five", part = "Rim2" } } },
	{ key = "Spoiler", tab = "Spoiler", kind = "choice", slot = "Spoiler", choices = { { "None" }, { "Low", part = "Spoiler2" }, { "Race", part = "Spoiler3" } } },
	{ key = "Lip", tab = "Parts", label = "Front lip", kind = "choice", slot = "Lip", choices = { { "None" }, { "Fitted", part = "Lip" } } },
	{ key = "Skirts", tab = "Parts", label = "Skirts", kind = "choice", slot = "Skirts", choices = { { "None" }, { "Fitted", part = "Skirt" } } },
	{ key = "Height", tab = "Stance", label = "Height", kind = "slider", from = -5, to = 6, step = .5, unit = "cm", tune = function(t, v) t.ride += v / 100 end },
	{ key = "Camber", tab = "Stance", label = "Camber", kind = "slider", from = 0, to = 9, step = .5, unit = "°", tune = function(t, v) t.grip *= 1 + .012 * v - .003 * v * v end }, -- about 2 degrees is best
	{ key = "Engine", tab = "Power", kind = "level", tune = up("power", .08) },
	{ key = "Brakes", tab = "Power", kind = "level", tune = up("brakes", .1) },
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
	local t = { power = 1, grip = 1, brakes = 1, ride = 0, stiff = 1 }
	for _, r in List.rows do if r.tune and set[r.key] ~= nil then r.tune(t, set[r.key]) end end
	return t, { tuneA = Vector3.new(t.power, t.grip, t.brakes), tuneB = Vector3.new(0, t.ride, t.stiff) }
end
return List
