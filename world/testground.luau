-- The parts of the test place that are about cars, on top of world/build.luau. Safe to rerun: replaces its own folder, touches nothing else but the parking spots.
-- Paddock with a bay per car, results board, four surface strips, braking boards, truck jump, landing marks, crash wall, start line.
local W = workspace.World
local V, C = Vector3.new, Color3.fromRGB
local old = W:FindFirstChild("Test") if old then old:Destroy() end
local T = Instance.new("Folder") T.Name = "Test"
local function P(props) local p = Instance.new(props.Class or "Part") props.Class = nil p.Anchored, p.TopSurface, p.BottomSurface = true, 0, 0 for k, v in props do p[k] = v end p.Parent = T return p end
local function paint(size, cf, col) return P({ Name = "Paint", Size = size, CFrame = cf, Color = col or C(226, 226, 222), Material = "SmoothPlastic", CanCollide = false, CanQuery = false, CanTouch = false, CastShadow = false }) end
local function words(text, w, h, cf, col) -- painted on the ground, read from the +Z side. A gui on a Top face runs along Z, hence the turn
	local p = P({ Name = "Words", Size = V(h, .05, w), CFrame = cf * CFrame.Angles(0, -math.pi / 2, 0), Transparency = 1, CanCollide = false, CanQuery = false, CanTouch = false, CastShadow = false })
	local g = Instance.new("SurfaceGui") g.Face, g.SizingMode, g.PixelsPerStud, g.LightInfluence, g.MaxDistance, g.Parent = Enum.NormalId.Top, Enum.SurfaceGuiSizingMode.PixelsPerStud, 20, 1, 420, p
	local t = Instance.new("TextLabel") t.Size, t.BackgroundTransparency, t.Text, t.TextScaled, t.TextColor3, t.FontFace, t.Parent = UDim2.fromScale(1, 1), 1, text, true, col or C(226, 226, 222), Font.fromName("BuilderSans", Enum.FontWeight.Bold), g
	return p
end
local flat = CFrame.new

-- one bay per car, in the order of the number keys, noses towards the pad
local cars = {}
do
	local rows = {}
	for _, m in game.ReplicatedStorage.CarKit.cars:GetChildren() do table.insert(rows, { m.Name, tonumber(m.Source:match("order = (%d+)")) or 99 }) end
	table.sort(rows, function(a, b) return a[2] < b[2] end)
	for n, r in rows do if n <= 10 then table.insert(cars, r[1]) end end
end
local spots = W.Spots
if not spots:GetAttribute("Moved") then for n = 5, 1, -1 do spots[tostring(n)].Name = tostring(n + #cars) end spots:SetAttribute("Moved", true) end
for n, id in cars do
	local x = (n - (#cars + 1) / 2) * 30
	local s = spots:FindFirstChild(tostring(n)) or Instance.new("Part")
	s.Name, s.Size, s.CFrame, s.Anchored, s.Transparency, s.CanCollide, s.CanQuery, s.CanTouch, s.Parent = tostring(n), V(8, .2, 18), flat(x, .1, 272), true, 1, false, false, false, spots
	words(tostring(n % 10), 5, 5, flat(x - 11, .08, 293.5)) words(id, 20, 4.6, flat(x + 3, .08, 293.5)) -- behind the car: people walk up from the spawn point
	if n > 1 then paint(V(.5, .06, 34), flat(x - 15, .04, 272)) end
end
paint(V(#cars * 30, .06, .5), flat(0, .04, 289))
for _, x in { -15 * #cars, 15 * #cars } do paint(V(.5, .06, 34), flat(x, .04, 272)) end

-- results board, behind the bays
local post = C(52, 54, 58)
P({ Name = "Board", Size = V(46, 17, .8), CFrame = flat(-104, 13.5, 306) * CFrame.Angles(0, math.pi, 0), Color = C(24, 26, 29), Material = "SmoothPlastic" })
for _, x in { -122, -86 } do P({ Name = "BoardPost", Size = V(1.2, 13, 1.2), Position = V(x, 6.5, 306.8), Color = post, Material = "Metal" }) end

-- four surfaces side by side, same length, so one run compares grip
for n, q in { { "Dirt", "Ground", C(122, 98, 72) }, { "Sand", "Sand", C(206, 182, 136) }, { "Grass", "Grass", C(92, 112, 60) }, { "Ice", "Ice", C(196, 214, 224) } } do
	local x = -88 + (n - 1) * 46
	P({ Name = "Surface" .. q[1], Size = V(40, .12, 190), Position = V(x, -.01, -205), Material = q[2], Color = q[3] })
	words(q[1], 20, 7, flat(x, .08, -102))
end

-- braking: line up, reach the line at any speed, count the metres
local bx = 60
paint(V(24, .06, 1.6), flat(bx, .04, 60), C(214, 60, 40)) words("Brake", 18, 6, flat(bx, .08, 68))
for m = 10, 50, 10 do paint(V(m % 50 == 0 and 24 or 14, .06, .5), flat(bx, .04, 60 - m * 3.57)) if 60 - m * 3.57 > -92 then words(m .. " m", 6, 2.6, flat(bx + 12, .08, 62 - m * 3.57)) end end

-- slalom lines and names for what was already here
for _, z in { 222, -272 } do paint(V(44, .06, 1.2), flat(-160, .04, z), C(214, 60, 40)) end
words("Slalom", 24, 7, flat(-160, .08, 231))
words("Drift", 22, 8, flat(210, .08, -86))
for n = 0, 47 do local a = n / 48 * math.pi * 2 paint(V(.6, .06, 6.6), flat(210 + math.cos(a) * 100, .04, -160 + math.sin(a) * 100) * CFrame.Angles(0, -a, 0)) end
words("Wet", 22, 8, flat(300, .1, 299))
words("Bumps", 24, 7, flat(-390, .08, 236))
words("Jump", 40, 8, flat(-300, .08, 40))

-- landing marks every 10 m past the two ramps, and a long one for trucks
for _, x in { -330, -270 } do for m = 10, 40, 10 do local z = -62 - m * 3.57 if z > -335 then paint(V(26, .06, .5), flat(x, .04, z)) words(m .. "", 4, 2.6, flat(x + 11, .08, z + 2.4)) end end end
local l, h = 24 * 3.57, 4 * 3.57
P({ Class = "WedgePart", Name = "Ramp", Size = V(34, h, l), CFrame = flat(-222, h / 2, 0) * CFrame.Angles(0, math.pi, 0), Material = "Concrete", Color = C(150, 148, 142) })
for m = 10, 60, 10 do local z = -l / 2 - m * 3.57 paint(V(30, .06, .5), flat(-222, .04, z)) words(m .. "", 4, 2.6, flat(-209, .08, z + 2.4)) end

-- crash wall at the end of a long run along the south edge
P({ Name = "CrashWall", Size = V(8, 14, 44), Position = V(-428, 7, -318), Material = "Concrete", Color = C(168, 166, 160) })
for n = 0, 3 do paint(V(.2, 2.2, 44), flat(-423.9, 2 + n * 3.4, -318), n % 2 == 0 and C(206, 52, 36) or C(232, 230, 224)) end
paint(V(520, .06, .5), flat(-160, .04, -304)) paint(V(520, .06, .5), flat(-160, .04, -332))
words("Crash", 22, 8, flat(90, .08, -318) * CFrame.Angles(0, math.pi / 2, 0))

-- lap line on the long straight
paint(V(37, .06, 2), flat(620, .1, 0)) for n = 0, 11 do paint(V(3, .07, 1), flat(603.5 + n * 3, .1, n % 2 == 0 and .5 or -.5), C(24, 24, 26)) end
T.Parent = W
return #T:GetChildren() .. " pieces, " .. #cars .. " bays"
