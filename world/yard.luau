-- The photo yard at the start point: slab driveway, lawn, bare woods, two houses. Runs after build.luau through tools/yard.py, which fills in TEX and DATA.
local TEX, DATA = nil, nil --@@
--@pack
local MS, W = game:GetService("MaterialService"), workspace.World
local old = W:FindFirstChild("Yard") if old then old:Destroy() end
local Y = Instance.new("Folder") Y.Name = "Yard"
local V, C, S = Vector3.new, Color3.fromRGB, 3.57
local rng = Random.new(4)
local function P(props, parent) local p = Instance.new(props.Class or "Part") props.Class = nil p.Anchored, p.TopSurface, p.BottomSurface = true, 0, 0 for k, v in props do p[k] = v end p.Parent = parent or Y return p end
local function variant(name, base, tex, tile)
	local m = MS:FindFirstChild(name) or Instance.new("MaterialVariant") m.Name, m.BaseMaterial, m.StudsPerTile, m.MaterialPattern = name, base, tile, "Organic"
	m.ColorMap, m.NormalMap, m.RoughnessMap = TEX[tex .. "_C"], TEX[tex .. "_N"], TEX[tex .. "_R"] m.Parent = MS
	pack(m)
end
variant("YardLawn", "Grass", "lawn", 15) variant("YardFloor", "Ground", "floor", 11) variant("YardRoof", "Slate", "roof", 11) variant("YardStone", "Brick", "stone", 12) variant("YardSiding", "WoodPlanks", "siding", 5)
MS:SetBaseMaterialOverride(Enum.Material.Grass, "YardLawn") MS:SetBaseMaterialOverride(Enum.Material.Ground, "YardFloor")
local T = workspace.Terrain
T:SetMaterialColor(Enum.Material.Grass, C(128, 128, 128)) T:SetMaterialColor(Enum.Material.Ground, C(128, 128, 128))
P({ Name = "Lawn", Size = V(440, 4, 126), Position = V(0, -2, 413), Material = "Grass", MaterialVariant = "YardLawn", Color = C(255, 255, 255) })
P({ Name = "Leaves", Size = V(440, 4, 154), Position = V(0, -2.03, 552), Material = "Ground", MaterialVariant = "YardFloor", Color = C(255, 255, 255) })

-- templates out of the imported files
local looks = {}
local function template(src, name, look)
	local d, q = src:FindFirstChild(name, true), DATA[name]
	local p = d:Clone() for _, c in p:GetChildren() do c:Destroy() end
	p.Name, p.Anchored, p.CanCollide, p.CanQuery, p.CanTouch, p.TextureID, p.Material, p.Color = name, true, false, false, false, "", "SmoothPlastic", C(255, 255, 255)
	p.Size = V(q.s[1], q.s[3], q.s[2]) p.CFrame = CFrame.new(-q.c[1], q.c[3], q.c[2])
	local a
	if looks[look] then a = looks[look]:Clone() a.Parent = p
	else -- the first user of a look waits for its maps to be packed, everyone after gets a copy
		a = Instance.new("SurfaceAppearance") a.ColorMap = TEX[look .. "_C"] if look == "twig" then a.AlphaMode = "Transparency" end
		if TEX[look .. "_N"] then a.NormalMap, a.RoughnessMap = TEX[look .. "_N"], TEX[look .. "_R"] end
		a.Parent = p p.Parent = workspace if TEX[look .. "_N"] then pack(a) end p.Parent = nil looks[look] = a
	end
	p.DoubleSided = look ~= "bark"
	pcall(function() p.RenderFidelity = look == "bark" and "Automatic" or "Precise" end)
	return p
end
local trees = {}
for _, k in { "t1", "t2", "t3", "t4", "t5", "t6", "b1", "b2" } do trees[k] = { template(workspace.imp_trees, k .. "_bark", "bark"), template(workspace.imp_trees, k .. "_twig", "twig") } end
local woods = Instance.new("Folder") woods.Name = "Woods" woods.Parent = Y
local count = 0
local function plant(k, x, y, z, near)
	local m = CFrame.new(x, y, z) * CFrame.Angles(0, rng:NextNumber() * 6.28, 0) local g = rng:NextNumber(.82, 1.12)
	for i, t in trees[k] do local p = t:Clone() p.Size *= g p.CFrame = m * CFrame.new(t.Position * g) p.CastShadow = near and true or i == 1 p.Color = C(255, 255, 255) p.Parent = woods end
	if k:sub(1, 1) == "t" then P({ Name = "Trunk", Shape = "Cylinder", Size = V(12, 1.5, 1.5) , CFrame = CFrame.new(x, y + 6, z) * CFrame.Angles(0, 0, math.pi / 2), Transparency = 1, CastShadow = false }, woods) end
	count += 1
end
-- driveway
local drive = template(workspace.imp_driveway, "driveway", "slab") drive.Name = "Driveway" drive.CastShadow = false drive.Parent = Y
for _, s in DATA.solids do local r = V(math.cos(s[3]), 0, math.sin(s[3])) P({ Name = "Slab", Size = V(22, 1, s[4] + 1), CFrame = CFrame.fromMatrix(V(s[1], -.4, s[2]), r, Vector3.yAxis), Material = "Concrete", Transparency = 1, CastShadow = false }) end
local function offPath(x, z) local b = 1e9 for _, p in DATA.path do b = math.min(b, (p[1] - x) ^ 2 + (p[2] - z) ^ 2) end return math.sqrt(b) end
-- turf: rows that follow the driveway's edge
local blades = { template(workspace.imp_lawn, "lawn1", "blade"), template(workspace.imp_lawn, "lawn2", "blade") }
local turf = Instance.new("Folder") turf.Name = "Turf" turf.Parent = Y
local run, last = 0, nil
for i, p in DATA.path do
	local a = V(p[1], 0, p[2])
	if last then run += (a - last).Magnitude end last = a
	local nx = DATA.path[i + 1]
	if nx and run >= 9.6 and p[2] > 355 and p[2] < 500 then run = 0
		local d = (V(nx[1], 0, nx[2]) - a).Unit local r = d:Cross(Vector3.yAxis)
		for _, side in { -1, 1 } do for row = 0, 2 do
			local at = a + r * side * (15.95 + row * 9.8) if at.Z > 474 then continue end
			local b = blades[rng:NextInteger(1, 2)]:Clone() b.CFrame = CFrame.fromMatrix(V(at.X, b.Size.Y / 2 - .02, at.Z), r * (rng:NextInteger(0, 1) * 2 - 1), Vector3.yAxis) b.CastShadow = false b.Parent = turf
		end end
	end
end
-- houses, metres
local function house(cf, garage)
	local h = Instance.new("Model") h.Name = "House"
	local WH, PITCH = 2.7, math.rad(33)
	local function box(x, y, z, w, hh, d, mat, var, col, extra) local q = { Size = V(w, hh, d) * S, CFrame = cf * CFrame.new(V(x, y, z) * S), Material = mat, Color = col or C(255, 255, 255) } if var then q.MaterialVariant = var end for k, v in extra or {} do q[k] = v end return P(q, h) end
	local function gable(x, z, w, d, along, wall) -- ridge runs along "along"; w is the span across it
		local rise = w / 2 * math.tan(PITCH) local yaw = along == "x" and CFrame.Angles(0, math.pi / 2, 0) or CFrame.identity
		local base = cf * CFrame.new(V(x, WH, z) * S) * yaw
		for _, sgn in { -1, 1 } do
			local L = (w / 2 + .55) / math.cos(PITCH)
			P({ Size = V(L, .16, d + 1) * S, CFrame = base * CFrame.new(V(sgn * (w / 2 + .55) / 2, rise / 2 - .55 * math.tan(PITCH) / 2 + .08, 0) * S) * CFrame.Angles(0, 0, -sgn * PITCH), Material = "Slate", MaterialVariant = "YardRoof", Color = C(255, 255, 255) }, h)
			for _, e in { -1, 1 } do
				P({ Class = "WedgePart", Size = V(.2, rise, w / 2) * S, CFrame = base * CFrame.new(V(sgn * w / 4, rise / 2, e * (d / 2 - .1)) * S) * CFrame.Angles(0, sgn * -math.pi / 2, 0), Material = "WoodPlanks", MaterialVariant = "YardSiding", Color = C(255, 255, 255) }, h)
				P({ Size = V(L, .24, .07) * S, CFrame = base * CFrame.new(V(sgn * (w / 2 + .55) / 2, rise / 2 - .55 * math.tan(PITCH) / 2 + .0, e * (d / 2 + .5)) * S) * CFrame.Angles(0, 0, -sgn * PITCH), Material = "SmoothPlastic", Color = C(214, 206, 190) }, h)
			end
		end
	end
	local function window(x, z, w, hh, shut) local y = 1.5
		box(x, y, z - .03, w + .2, hh + .2, .12, "SmoothPlastic", nil, C(226, 222, 212)) box(x, y, z - .07, w, hh, .1, "SmoothPlastic", nil, C(26, 30, 34), { Reflectance = .22 })
		box(x, y, z - .1, .05, hh, .1, "SmoothPlastic", nil, C(226, 222, 212)) box(x, y, z - .1, w, .05, .1, "SmoothPlastic", nil, C(226, 222, 212))
		if shut then for _, q in { -1, 1 } do box(x + q * (w / 2 + .32), y, z - .05, .4, hh + .1, .1, "Wood", nil, C(150, 92, 48)) end end
	end
	box(0, WH / 2, 0, 15, WH, 8.5, "WoodPlanks", "YardSiding") gable(0, 0, 8.5, 15, "x")
	box(0, .45, -4.3, 15, .9, .12, "Brick", "YardStone")
	box(-3.6, WH / 2, -4.6, 5.4, WH, 4, "Brick", "YardStone") gable(-3.6, -3.6, 5.4, 6, "z")
	window(-3.6, -6.6, 1.5, 1.4, true) window(2.4, -4.25, 1.1, 1.3, true) window(5.4, -4.25, 1.1, 1.3, true)
	box(.1, 1.05, -4.3, .95, 2.1, .1, "Wood", nil, C(92, 52, 34)) box(.1, .06, -5, 2.2, .14, 1.4, "Concrete", nil, C(176, 168, 154))
	box(4.6, 4.6, 1.4, .9, 2.4, .7, "Brick", "YardStone")
	if garage then box(10.4, WH / 2, -.6, 6.2, WH, 7, "WoodPlanks", "YardSiding") gable(10.4, -.6, 6.2, 7, "z") box(10.4, 1.15, -4.12, 4.9, 2.25, .1, "SmoothPlastic", nil, C(222, 216, 204)) for i = 1, 3 do box(10.4, i * .56, -4.18, 4.9, .03, .06, "SmoothPlastic", nil, C(150, 145, 136)) end end
	h.Parent = Y
end
-- fronts face -Z, towards the pad and the camera
house(CFrame.new(78, 0, 512) * CFrame.Angles(0, math.rad(-8), 0), false)
house(CFrame.new(-120, 0, 546) * CFrame.Angles(0, math.rad(14), 0), true)
local homes = { V(78, 0, 508), V(-120, 0, 546), V(-150, 0, 535) }
-- woods
local spots = {}
local function free(x, z, gap) for _, s in spots do if (s.X - x) ^ 2 + (s.Z - z) ^ 2 < gap * gap then return false end end return true end
local kinds = { "t1", "t1", "t2", "t2", "t3", "t3", "t4", "t4", "t5", "t5", "t6", "b1", "b2" }
local function scatter(n, x0, x1, z0, z1, gap, near)
	for _ = 1, n do local x, z = rng:NextNumber(x0, x1), rng:NextNumber(z0, z1)
		local ok = offPath(x, z) > 21 and free(x, z, gap)
		for _, h in homes do local d = V(x, 0, z) - h if math.abs(d.X) < 34 and d.Z < 22 and d.Z > -30 then ok = false end end
		if ok then table.insert(spots, V(x, 0, z)) plant(kinds[rng:NextInteger(1, #kinds)], x, -.2, z, near) end end
end
scatter(420, -212, 212, 482, 622, 9.5, false)
scatter(70, 96, 212, 372, 482, 13, false) scatter(70, -212, -96, 372, 482, 13, false)
plant("t2", 44, -.1, 452, true) plant("t4", -52, -.1, 428, true) plant("b1", 58, -.1, 476) plant("b2", -20, -.1, 487) plant("b1", 22, -.1, 484)
-- painted woods behind the real ones
local function card(x, z, yaw, w) local p = P({ Name = "FarWoods", Size = V(w, w / 2, .2), CFrame = CFrame.new(x, w / 4 - 2, z) * CFrame.Angles(0, yaw, 0), Transparency = 1, CanCollide = false, CanQuery = false, CanTouch = false, CastShadow = false }, woods) for _, f in { "Front", "Back" } do local d = Instance.new("Decal") d.Face = f d.Texture = TEX.woods_C d.Parent = p end end
for _, x in { -150, 50, 210 } do card(x, 634, 0, 200) card(x - 70, 660, 0, 230) end
for _, s in { -1, 1 } do card(s * 226, 560, math.pi / 2, 200) card(s * 226, 420, math.pi / 2, 190) end
-- trees along the loop, away from tarmac
local rp = RaycastParams.new() rp.FilterType = Enum.RaycastFilterType.Include rp.FilterDescendantsInstances = { T }
local far = 0
for _ = 1, 1500 do
	if far >= 330 then break end
	local x, z = rng:NextNumber(-1350, 900), rng:NextNumber(-1400, 1400)
	if math.abs(x) < 500 and math.abs(z) < 400 or math.abs(x) < 260 and z > 300 and z < 700 then continue end
	local h = workspace:Raycast(V(x, 260, z), V(0, -500, 0), rp) if not h or h.Material ~= Enum.Material.Grass then continue end
	local clear = true
	for a = 0, 7 do local q = workspace:Raycast(V(x + math.cos(a * .785) * 34, 260, z + math.sin(a * .785) * 34), V(0, -500, 0), rp) if q and q.Material == Enum.Material.Asphalt then clear = false break end end
	if clear then for i = 1, rng:NextInteger(1, 3) do local ax, az = x + rng:NextNumber(-16, 16) * (i - 1) / 2, z + rng:NextNumber(-16, 16) * (i - 1) / 2 local g = workspace:Raycast(V(ax, 260, az), V(0, -500, 0), rp) if g then plant(kinds[rng:NextInteger(1, #kinds)], ax, g.Position.Y - .4, az, false) far += 1 end end end
end
Y.Parent = W
for _, n in { "imp_trees", "imp_lawn", "imp_driveway" } do local m = workspace:FindFirstChild(n) if m then m:Destroy() end end
local tris = 0
return count .. " trees, " .. #turf:GetChildren() .. " turf patches, " .. #Y:GetDescendants() .. " objects, " .. slow .. " pack retries"
