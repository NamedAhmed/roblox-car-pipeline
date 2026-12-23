-- Builds the breakable kit (ReplicatedStorage.Breakables, from the uploaded file) and puts this yard's props in workspace.World.Props. Edit mode, through tools/props.py, which fills in DATA.
-- One more prop: a row in src/kit/Breakables.luau, a model in tools/props_mesh.py (or a Folder with a part "Whole" in ReplicatedStorage.Breakables), a line in PLACES.
local DATA = nil --@@
--@pack
local CS, RS, S = game:GetService("CollectionService"), game.ReplicatedStorage, 3.57
local V, C = Vector3.new, Color3.fromRGB

-- the kit ------------------------------------------------------------
local src = workspace:FindFirstChild("imp_props")
if src then
	local old = RS:FindFirstChild("Breakables") if old then old:Destroy() end
	local kit = Instance.new("Folder") kit.Name = "Breakables"
	local meshes, looks = {}, {}
	for _, d in src:GetDescendants() do if d:IsA("MeshPart") then meshes[d.Name] = d end end
	for name, q in DATA do
		local kind, piece = name:match("^(%w+)%.(.+)$")
		local d = meshes[name] if not d then warn("no mesh " .. name) continue end
		local p = d:Clone() local a = p:FindFirstChildOfClass("SurfaceAppearance") if a then a.Parent = nil end for _, c in p:GetChildren() do c:Destroy() end
		p.Name = piece == "whole" and "Whole" or piece
		p.Anchored, p.CanCollide, p.CanTouch, p.CanQuery, p.TextureID, p.Material, p.Color = true, piece == "whole", false, piece == "whole", "", "SmoothPlastic", C(255, 255, 255)
		p.Size, p.CFrame = V(q.s[1], q.s[3], q.s[2]), CFrame.new(-q.c[1], q.c[3], q.c[2])
		p.PivotOffset = CFrame.new(-p.Position) -- its pivot is the middle of its foot, so anyone can place it with PivotTo
		p.CollisionFidelity, p.CastShadow = "Box", piece == "whole" or math.max(q.s[1], q.s[2], q.s[3]) > 1.2
		if looks[q.m] then looks[q.m]:Clone().Parent = p elseif a then looks[q.m] = a a.Parent = p p.Parent = workspace pack(a) p.Parent = nil end
		local f = kit:FindFirstChild(kind) or Instance.new("Folder") f.Name = kind f.Parent = kit
		p.Parent = f
		if piece == "whole" then p:SetAttribute("Kind", kind) CS:AddTag(p, "Breakable") end
	end
	kit.Parent = RS
	src:Destroy()
end
local kit = RS.Breakables

-- the yard -----------------------------------------------------------
local W = workspace.World
local was = W:FindFirstChild("Props") if was then was:Destroy() end
local F = Instance.new("Folder") F.Name = "Props"
local rng = Random.new(8)
local count = 0
local function put(kind, x, z, yaw, y)
	local p = kit[kind].Whole:Clone() p.Name = kind
	p:PivotTo(CFrame.new(x, y or 0, z) * CFrame.Angles(0, math.rad(yaw or 0), 0)) p.Parent = F count += 1
end
-- kind, x, z, degrees, height
local PLACES = {
	-- gateway: brick wings, then fence
	{ "wall", 24, 352 }, { "wall", 31.2, 352 }, { "wall", 38.4, 352 }, { "wall", -24, 352 }, { "wall", -31.2, 352 }, { "wall", -38.4, 352 },
	{ "mailbox", -18.6, 349 }, { "sign", 18.8, 347 }, { "lamp", 19.2, 356 }, { "lamp", -20.4, 418 }, { "lamp", 12, 452 },
	-- rubbish day
	{ "bin", 20, 364, 20 }, { "bin", 22.6, 365.4, 200 }, { "box", 24.6, 363.2, 35 }, { "box", 24.4, 363.1, 60, 1.4 },
	-- lawn
	 { "crate", 50.5, 421, 12 }, { "crate", 47.2, 421.6, -5 }, { "crate", 49, 421.2, 30, 2.86 },
	-- builders' corner on the tarmac
	{ "jersey", 118, 322 }, { "jersey", 126.5, 322.4, 3 }, { "jersey", 135, 322, -2 }, { "jersey", 143.4, 321.4, -9 }, { "sign", 112, 324, -20 },
	{ "crate", 122, 333, 10 }, { "crate", 125.6, 333.6, -6 }, { "crate", 123.6, 333.2, 25, 2.86 }, { "barrel", 131, 332 }, { "barrel", 133.4, 333, 30 }, { "barrel", 131.6, 334.4, 90 }, { "bin", 138, 333, 60 }, { "wall", 150, 333, 12 }, { "box", 128, 330.4, 20 },
}
for i = 0, 4 do table.insert(PLACES, { "fence", 47 + i * 8.6, 352 }) table.insert(PLACES, { "fence", -47 - i * 8.6, 352 }) end
for i = 0, 7 do table.insert(PLACES, { "cone", 104 + i * 7, 312 + math.sin(i) * .6, i * 40 }) end
for _, q in PLACES do put(unpack(q)) end

-- the test pad's own cones join in: tags only, nothing is moved
local course = W:FindFirstChild("Course")
if course then for _, p in course:GetChildren() do if p.Name == "Cone" then p:SetAttribute("Kind", "cone") CS:AddTag(p, "Breakable") count += 1 end end end

F.Parent = W
return count .. " breakables, ".. slow .. " pack retries, kit " .. #kit:GetChildren() .. " kinds"
