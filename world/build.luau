-- Proving ground and road loop. Safe to rerun: it replaces its own work. Studs.
local old = workspace:FindFirstChild("World") if old then old:Destroy() end
local bp = workspace:FindFirstChild("Baseplate") if bp then bp:Destroy() end
local W = Instance.new("Folder") W.Name = "World"
local function P(props, parent) local p = Instance.new(props.Class or "Part") props.Class = nil p.Anchored, p.TopSurface, p.BottomSurface = true, 0, 0 for k, v in props do p[k] = v end p.Parent = parent or W return p end
local V, C = Vector3.new, Color3.fromRGB
local CLEAN = { CanCollide = false, CanQuery = false, CanTouch = false, CastShadow = false }
local function paint(size, cf, col, parent) local p = P({ Size = size, CFrame = cf, Color = col or C(226, 226, 222), Material = "SmoothPlastic", Name = "Paint" }, parent) for k, v in CLEAN do p[k] = v end return p end

-- the loop, x z height
local pts = { { 620, 1050, 0 }, { 620, 600, 0 }, { 620, 0, 0 }, { 620, -600, 0 }, { 620, -1000, 0 }, { 520, -1230, 4 }, { 250, -1290, 14 }, { 40, -1120, 26 }, { -90, -900, 34 }, { -330, -840, 40 }, { -560, -1010, 48 }, { -820, -1120, 50 }, { -1080, -960, 40 }, { -1110, -690, 28 }, { -900, -520, 22 }, { -760, -330, 18 }, { -930, -120, 12 }, { -1150, 60, 8 }, { -1160, 360, 14 }, { -920, 500, 24 }, { -780, 720, 30 }, { -930, 960, 24 }, { -800, 1180, 14 }, { -480, 1220, 8 }, { -250, 1040, 6 }, { 20, 960, 4 }, { 230, 1080, 2 }, { 400, 1260, 0 }, { 570, 1230, 0 } }
local road = {}
local n = #pts
for i = 1, n do
	local a, b, c, d = pts[(i - 2) % n + 1], pts[i], pts[i % n + 1], pts[(i + 1) % n + 1]
	local len = math.sqrt((c[1] - b[1]) ^ 2 + (c[2] - b[2]) ^ 2)
	local m = math.ceil(len / 12)
	for k = 0, m - 1 do
		local t = k / m
		local o = {}
		for j = 1, 3 do o[j] = .5 * (2 * b[j] + (c[j] - a[j]) * t + (2 * a[j] - 5 * b[j] + 4 * c[j] - d[j]) * t * t + (3 * b[j] - a[j] - 3 * c[j] + d[j]) * t * t * t) end
		table.insert(road, o)
	end
end
for x = 440, 620, 12 do table.insert(road, { x, 0, 0, link = true }) end -- pad to straight

-- heights on a 4 stud grid
local LO, HI, HALF = -1500, 1500, 21
local N = (HI - LO) / 4
local near, high = table.create(N * N, 1e9), table.create(N * N, 0)
for idx, r in road do
	local ci, cj = math.floor((r[1] - LO) / 4), math.floor((r[2] - LO) / 4)
	for i = math.max(0, ci - 48), math.min(N - 1, ci + 48) do
		local dx = LO + i * 4 + 2 - r[1]
		for j = math.max(0, cj - 48), math.min(N - 1, cj + 48) do
			local dz = LO + j * 4 + 2 - r[2]
			local d = dx * dx + dz * dz
			local k = i * N + j + 1
			if d < near[k] then near[k] = d high[k] = r[3] end
		end
	end
	if idx % 60 == 0 then task.wait() end
end
-- soften the height between road samples so the surface has no steps
for i = 1, N - 2 do for j = 1, N - 2 do local k = i * N + j + 1 if near[k] < 1600 then high[k] = (high[k] * 2 + high[k - 1] + high[k + 1] + high[k - N] + high[k + N]) / 6 end end if i % 100 == 0 then task.wait() end end
local PX, PZ = 470, 370
local function smooth(t) t = math.clamp(t, 0, 1) return t * t * (3 - 2 * t) end
local T = workspace.Terrain
T:Clear()
local Y0, YN = -32, 44
local M = Enum.Material
for ci = 0, N - 1, 50 do
	for cj = 0, N - 1, 50 do
		local ni, nj = math.min(50, N - ci), math.min(50, N - cj)
		local mat, occ = table.create(ni), table.create(ni)
		for i = 1, ni do mat[i], occ[i] = {}, {} for y = 1, YN do mat[i][y], occ[i][y] = table.create(nj, M.Air), table.create(nj, 0) end end
		for i = 1, ni do for j = 1, nj do
			local x, z = LO + (ci + i - 1) * 4 + 2, LO + (cj + j - 1) * 4 + 2
			local k = (ci + i - 1) * N + (cj + j - 1) + 1
			local d = math.sqrt(near[k])
			local hills = 14 + 34 * math.noise(x / 420, z / 420, 3.1) + 12 * math.noise(x / 130, z / 130, 7.7) + math.max(0, math.max(math.abs(x), math.abs(z)) - 1200) * .22
			local pad = math.sqrt(math.max(0, math.abs(x) - PX) ^ 2 + math.max(0, math.abs(z) - PZ) ^ 2)
			pad = math.min(pad, math.sqrt(math.max(0, math.abs(x) - 236) ^ 2 + math.max(0, math.abs(z - 480) - 170) ^ 2)) -- the photo yard, world/yard.luau
			local h = hills
			h = h + (0 - h) * (1 - smooth(pad / 170))
			h = h + (high[k] - .5 * smooth((d - HALF) / 10) - h) * (1 - smooth((d - HALF - 8) / 130))
			local under = math.abs(x) < 446 and math.abs(z) < 346 or math.abs(x) < 216 and z > 340 and z < 624
			if under then h = -3 end
			h -= 2 -- Roblox draws the surface half a voxel above the fill level
			local m = d < HALF + 1 and M.Asphalt or d < HALF + 6 and M.Ground or pad < 6 and M.Ground or M.Grass
			for y = 1, YN do
				local o = math.clamp((h - (Y0 + (y - 1) * 4)) / 4, 0, 1)
				if o > 0 then mat[i][y][j], occ[i][y][j] = m, o end
			end
		end end
		local r = Region3.new(V(LO + ci * 4, Y0, LO + cj * 4), V(LO + (ci + ni) * 4, Y0 + YN * 4, LO + (cj + nj) * 4))
		T:WriteVoxels(r, 4, mat, occ)
		task.wait()
	end
end
local MS = game:GetService("MaterialService")
local mv = MS:FindFirstChild("RoadAsphalt") or Instance.new("MaterialVariant") mv.Name, mv.BaseMaterial, mv.StudsPerTile, mv.MaterialPattern = "RoadAsphalt", "Asphalt", 18, "Organic" -- 5 m scan, tools/ground.py
mv.ColorMap, mv.NormalMap, mv.RoughnessMap = "rbxassetid://127760997988755", "rbxassetid://90314140180658", "rbxassetid://76280264951911" mv.Parent = MS
MS:SetBaseMaterialOverride(M.Asphalt, "RoadAsphalt") -- pad and terrain road alike
T:SetMaterialColor(M.Asphalt, C(128, 127, 125)) T:SetMaterialColor(M.Grass, C(88, 104, 58)) T:SetMaterialColor(M.Ground, C(112, 98, 78))

-- pad
P({ Name = "Pad", Size = V(900, 4, 700), Position = V(0, -2, 0), Material = "Asphalt", MaterialVariant = "RoadAsphalt", Color = C(255, 255, 255) })
W.Parent = workspace
local lines = Instance.new("Folder") lines.Name = "Lines" lines.Parent = W
paint(V(880, .06, 1.2), CFrame.new(0, .03, 340), nil, lines) paint(V(880, .06, 1.2), CFrame.new(0, .03, -340), nil, lines) paint(V(1.2, .06, 680), CFrame.new(-440, .03, 0), nil, lines)
paint(V(1.2, .06, 310), CFrame.new(440, .03, 185), nil, lines) paint(V(1.2, .06, 310), CFrame.new(440, .03, -185), nil, lines)
-- edge lines and centre dashes on the loop
local rp = RaycastParams.new() rp.FilterType = Enum.RaycastFilterType.Include rp.FilterDescendantsInstances = { T }
local loop = {} for _, r in road do if not r.link then table.insert(loop, r) end end
local function ground(x, z) local h = workspace:Raycast(V(x, 200, z), V(0, -400, 0), rp) return h and h.Position end
for i = 1, #loop do
	local a, b, c = loop[(i - 2) % #loop + 1], loop[i], loop[i % #loop + 1]
	local e = loop[(i + 1) % #loop + 1]
	local d1, d2 = V(c[1] - a[1], 0, c[2] - a[2]).Unit, V(e[1] - b[1], 0, e[2] - b[2]).Unit
	local r1, r2 = d1:Cross(Vector3.yAxis), d2:Cross(Vector3.yAxis)
	for _, off in { -18.5, 0, 18.5 } do
		local nearPad = off < 0 and b[1] > 600 and math.abs(b[2]) < 30
		if (off ~= 0 or i % 3 == 0) and not nearPad then
			local p, q = ground(b[1] + r1.X * off, b[2] + r1.Z * off), ground(c[1] + r2.X * off, c[2] + r2.Z * off)
			if p and q then paint(V(off == 0 and .7 or .9, .06, (q - p).Magnitude + (off == 0 and -3 or .3)), CFrame.lookAt((p + q) / 2 + V(0, .06, 0), q + V(0, .06, 0)), nil, lines) end
		end
	end
	if i % 5 == 0 then for _, off in { -25, 25 } do local p = ground(b[1] + r1.X * off, b[2] + r1.Z * off) if p and not (b[1] > 600 and math.abs(b[2]) < 40) then
		P({ Name = "Post", Size = V(.5, 3.4, .5), Position = p + V(0, 1.5, 0), Color = C(232, 232, 228), Material = "SmoothPlastic", CanCollide = false, CanTouch = false }, lines)
		P({ Name = "Reflector", Size = V(.55, .6, .55), Position = p + V(0, 2.5, 0), Color = off > 0 and C(214, 44, 30) or C(240, 150, 30), Material = "SmoothPlastic", CanCollide = false, CanQuery = false, CanTouch = false }, lines)
	end end end
	if i % 80 == 0 then task.wait() end
end

-- things to do on the pad
local Q = Instance.new("Folder") Q.Name = "Course" Q.Parent = W
for _, r in { { -330, -40, 10, 2.2 }, { -270, -40, 13, 3.4 } } do -- ramps, metres long and high
	local l, h = r[3] * 3.57, r[4] * 3.57
	P({ Class = "WedgePart", Name = "Ramp", Size = V(30, h, l), CFrame = CFrame.new(r[1], h / 2, r[2]) * CFrame.Angles(0, math.pi, 0), Material = "Concrete", Color = C(150, 148, 142) }, Q)
end
for i = 0, 9 do P({ Name = "Bump", Shape = "Cylinder", Size = V(40, 5, 5), CFrame = CFrame.new(-390, -2.15, 220 - i * 16), Material = "Concrete", Color = C(168, 160, 60) }, Q) end
local wet = P({ Name = "WetPatch", Size = V(150, .1, 150), Position = V(300, -.02, 215), Material = "SmoothPlastic", Color = C(42, 45, 50), Reflectance = .18 }, Q) wet:AddTag("Wet")
local cone = game.ReplicatedStorage:FindFirstChild("CarBodies") and game.ReplicatedStorage.CarBodies:FindFirstChild("cone")
local function putCone(x, z)
	local base = P({ Name = "Cone", Size = V(1.5, 2.4, 1.5), Position = V(x, 1.2, z), Transparency = 1, Anchored = false, CustomPhysicalProperties = PhysicalProperties.new(.25, .6, .2) }, Q)
	if cone then local m = cone:Clone() local k = 2.6 / m:GetExtentsSize().Y m:ScaleTo(k) m:PivotTo(CFrame.new(x, 0, z)) for _, p in m:GetChildren() do if p:IsA("BasePart") then p.Anchored = false p.Massless = true p.CanCollide = false p.CanQuery = false local w = Instance.new("WeldConstraint") w.Part0 = base w.Part1 = p w.Parent = p p.Parent = base end end end
end
for i = 0, 9 do putCone(-160, 200 - i * 50) end -- slalom, 14 m apart
for i = 0, 15 do local a = i / 16 * math.pi * 2 putCone(210 + math.cos(a) * 60, -160 + math.sin(a) * 60) end -- drift circle, 17 m radius
local spots = Instance.new("Folder") spots.Name = "Spots" spots.Parent = W
for i, q in { V(0, .2, 398), V(34, .1, 318), V(-34, .1, 318), V(-68, .1, 318), V(68, .1, 318) } do P({ Name = tostring(i), Size = V(8, .2, 18), Position = q, Transparency = 1, CanCollide = false, CanQuery = false, CanTouch = false }, spots) end
P({ Name = "Stress", Size = V(1, .2, 1), Position = V(60, .1, 60), Transparency = 1, CanCollide = false, CanQuery = false, CanTouch = false }, spots)
local sp = workspace:FindFirstChildOfClass("SpawnLocation") or Instance.new("SpawnLocation") sp.Parent = workspace
sp.Anchored = true sp.Size = V(8, .2, 8) sp.CFrame = CFrame.new(-17, .1, 384) sp.Transparency = 1 sp.CanCollide = false for _, d in sp:GetChildren() do d:Destroy() end

local L = game.Lighting
L.ClockTime, L.GeographicLatitude, L.Brightness, L.ExposureCompensation, L.EnvironmentDiffuseScale, L.EnvironmentSpecularScale, L.ShadowSoftness = 15.5, 32, 3.1, .1, .75, 1, .1
L.Ambient, L.OutdoorAmbient = C(60, 58, 56), C(112, 110, 108) -- neutral, or shadows and grey tarmac go blue
for _, k in L:GetChildren() do if k:IsA("Sky") then k:Destroy() end end
local sky = Instance.new("Sky") sky.Name = "EnvSky" sky.CelestialBodiesShown = false sky.StarCount = 0 -- photographed sky turned to match the sun, tools/sky.py
sky.SkyboxFt = "rbxassetid://97661651603149" sky.SkyboxBk = "rbxassetid://137994762425277" sky.SkyboxLf = "rbxassetid://73661954705341" sky.SkyboxRt = "rbxassetid://140281813005420" sky.SkyboxUp = "rbxassetid://73035640215823" sky.SkyboxDn = "rbxassetid://114474176328075" sky.Parent = L
local grade = L:FindFirstChildOfClass("ColorCorrectionEffect") or Instance.new("ColorCorrectionEffect", L) grade.Contrast, grade.Saturation, grade.TintColor = .07, -.08, C(255, 250, 243)
pcall(function() L.LightingStyle = Enum.LightingStyle.Realistic end)
local A = L:FindFirstChildOfClass("Atmosphere") or Instance.new("Atmosphere", L) A.Density, A.Offset, A.Haze, A.Glare, A.Color, A.Decay = .2, .2, .5, .05, C(200, 206, 212), C(130, 134, 138)
for _, e in L:GetChildren() do if e:IsA("DepthOfFieldEffect") then e.Enabled = false elseif e:IsA("BloomEffect") then e.Intensity, e.Threshold, e.Size = .25, 1.4, 18 end end
workspace.AuthorityMode = Enum.AuthorityMode.Server
game:GetService("SoundService").DefaultListenerLocation = Enum.ListenerLocation.Camera -- set here only: writing it while playing freezes the client
workspace.StreamingMinRadius, workspace.StreamingTargetRadius = 600, 1600
return #loop .. " road pieces, " .. #W:GetDescendants() .. " objects, authority " .. tostring(workspace.AuthorityMode)
