-- Dust, mud and snow on cars. Dust tints the paint. Mud and snow are thin skins shaped once from each body with rays, one mesh per kind, so a car costs two draw calls at most.
local AssetService, RS = game:GetService("AssetService"), game:GetService("ReplicatedStorage")
local Grime = {}
local V, C, clamp, noise = Vector3.new, Color3.new, math.clamp, math.noise
local DUST, MUD, NEAR = C(.74, .62, .47), C(.36, .27, .18), 170 -- studs: skins are not drawn further away
local api
local cars = {} -- v -> { base = { part = colour }, last, skins }
local made = {} -- body name .. kind -> Content or false

local ray = RaycastParams.new()
ray.FilterType = Enum.RaycastFilterType.Include
local function copyOf(v) -- a hidden copy of the body, high above the map, that only the rays see
	local m, up = Instance.new("Model"), V(0, 3200, 0)
	for _, p in RS.CarBodies[v.look.body]:GetChildren() do
		if p:IsA("BasePart") and not p.Name:find("^Wheel") and not p.Name:find("^Mid") then
			local q = p:Clone()
			q:ClearAllChildren()
			q.Anchored, q.CanQuery, q.CanCollide, q.CFrame = true, true, false, q.CFrame + up
			q.Parent = m
		end
	end
	m.Parent = workspace
	return m, up
end
-- One skin. cells across a and b, cast(a, b) -> where the ray starts and goes, alpha(point, hit) -> how thick there, 0 to 1
local function skin(m, up, na, nb, cast, alpha, colour, lift)
	local e = AssetService:CreateEditableMesh()
	ray.FilterDescendantsInstances = { m }
	local c = e:AddColor(colour, 1)
	local grid, any = {}, false
	for a = 0, na do
		grid[a] = {}
		for b = 0, nb do
			local from, dir = cast(a / na, b / nb)
			local hit = workspace:Raycast(from + up, dir, ray)
			local k = hit and alpha(hit.Position - up, hit) or 0
			if hit then
				local at = hit.Position - up + hit.Normal * (lift * k)
				grid[a][b] = { id = e:AddVertex(at), at = at, k = k, n = e:AddNormal(hit.Normal), c = e:AddColor(colour, clamp(k * 1.4, 0, 1)) }
			end
		end
		if a % 6 == 0 then task.wait() end
	end
	local function tri(p, q, r)
		if (p.at - q.at).Magnitude > 1.5 or (q.at - r.at).Magnitude > 1.5 or (p.at - r.at).Magnitude > 1.5 then return end
		local f = e:AddTriangle(p.id, q.id, r.id)
		e:SetFaceNormals(f, { p.n, q.n, r.n })
		e:SetFaceColors(f, { p.c, q.c, r.c })
		any = true
	end
	for a = 0, na - 1 do for b = 0, nb - 1 do
		local p, q, r, s = grid[a][b], grid[a + 1][b], grid[a + 1][b + 1], grid[a][b + 1]
		if p and q and r and s and p.k + q.k + r.k + s.k > .1 then
			local out = (q.at - p.at):Cross(s.at - p.at)
			local n = (workspace.CurrentCamera and select(2, cast(0, 0)) or Vector3.zero)
			if out:Dot(n) < 0 then tri(p, q, r) tri(p, r, s) else tri(p, r, q) tri(p, s, r) end
		end
	end end
	if c then e:RemoveUnused() end
	return any and e or nil
end
local function make(v, kind)
	local key = v.look.body .. kind
	if made[key] ~= nil then return made[key] end
	made[key] = false
	local m, up = copyOf(v)
	local box, size = m:GetBoundingBox()
	local mid, h = box.Position - up, size / 2
	local out = {}
	local function keep(e) if e then table.insert(out, e) end end
	local ok, err = pcall(function()
		if kind == "Snow" then
			keep(skin(m, up, 18, 34, function(a, b) return V(mid.X + (a * 2 - 1) * h.X * .97, mid.Y + h.Y + 2, mid.Z + (b * 2 - 1) * h.Z * .97), V(0, -size.Y - 2, 0) end,
				function(p, hit) return hit.Normal.Y > .55 and p.Y > mid.Y - h.Y * .45 and clamp((hit.Normal.Y - .55) * 3, 0, 1) * (.75 + noise(p.X * .8, p.Z * .8) * .5) or 0 end, C(.95, .97, 1), .16))
		else
			local low, tall = mid.Y - h.Y, size.Y
			local function dirty(p) -- thick at the bottom and behind the wheels, broken up by noise
				local back = 0
				for _, z in { -v.look.front, -v.look.rear } do local d = p.Z - z if d > 0 then back = math.max(back, 1 - d / 3) end end
				local y = (p.Y - low) / tall
				return clamp((1 - y * (2.2 - back)) * 1.1 + noise(p.X * 1.4, p.Y * 1.4, p.Z * 1.4) * .9, 0, 1)
			end
			for _, side in { -1, 1 } do
				keep(skin(m, up, 30, 9, function(a, b) return V(mid.X + side * (h.X + 1), low + b * tall * .72 + .05, mid.Z + (a * 2 - 1) * h.Z * .97), V(-side * (h.X + 1), 0, 0) end, dirty, MUD, .03))
			end
			keep(skin(m, up, 14, 9, function(a, b) return V(mid.X + (a * 2 - 1) * h.X * .95, low + b * tall * .72 + .05, mid.Z + h.Z + 1), V(0, 0, -h.Z) end, dirty, MUD, .03))
		end
	end)
	m:Destroy()
	if not ok then warn("grime " .. key .. ": " .. tostring(err)) return false end
	local list = {}
	for _, e in out do
		local good, part = pcall(function() return AssetService:CreateMeshPartAsync(Content.fromObject(e), { CollisionFidelity = Enum.CollisionFidelity.Box }) end)
		if good then
			part.Name, part.CanCollide, part.CanQuery, part.CanTouch, part.Massless, part.CastShadow, part.DoubleSided = kind, false, false, false, true, false, true
			part.Material = kind == "Snow" and Enum.Material.Snow or Enum.Material.Mud
			local center = e:GetCenter()
			part.CFrame = CFrame.new(center)
			table.insert(list, { part = part, at = center })
		end
	end
	made[key] = #list > 0 and list or false
	return made[key]
end

local function tint(v, m, dust, wet)
	local k = dust * .75
	for _, list in v.parts do
		for _, p in list do
			if p.Name == "Glass" or p.Name == "Head" or p.Name == "Tail" or not p.Parent then continue end
			local sa = p:FindFirstChildOfClass("SurfaceAppearance")
			local o = sa or p
			local now = o.Color
			if m.last[o] ~= now then m.base[o] = now end -- somebody painted it since
			local c = m.base[o]:Lerp(DUST, k)
			if wet then c = C(c.R * .82, c.G * .82, c.B * .84) end
			o.Color = c
			m.last[o] = o.Color
		end
	end
end
function Grime.start(a) api = a end
function Grime.add(v) cars[v] = { base = {}, last = {}, skins = {}, shown = {}, dust = 0 } end
function Grime.remove(v) cars[v] = nil end
local clock, busy = 0, false
function Grime.update(dt)
	clock += dt
	if clock < .3 then return end
	clock = 0
	local eye = workspace.CurrentCamera.CFrame.Position
	local sky = workspace:GetAttribute("Weather")
	local wet = sky == "rain" or sky == "storm"
	for v, m in cars do
		if not v.root.Parent then continue end
		local near = (v.root.Position - eye).Magnitude < NEAR
		local dust = v.car:GetAttribute("Dirt") or 0
		local at = dust + (wet and 2 or 0)
		if near and at ~= m.at then m.at = at tint(v, m, dust, wet) end
		for _, kind in { "Mud", "Snow" } do
			local x = near and v.car:GetAttribute(kind) or 0
			if x < .04 then x = 0 end
			local mine = m.skins[kind]
			if x > 0 and not mine and not busy then
				if made[v.look.body .. kind] == nil then
					busy = true
					task.spawn(function() make(v, kind) busy = false end)
				elseif made[v.look.body .. kind] then
					mine = {}
					for _, s in made[v.look.body .. kind] do
						local p = s.part:Clone()
						p.Size *= v.k
						p.Anchored = false
						local w = Instance.new("Weld")
						w.Part0, w.Part1, w.C0, w.Parent = v.body, p, CFrame.new(s.at * v.k), p
						p.Parent = v.model
						table.insert(mine, { p = p, w = w, home = w.C0 })
					end
					m.skins[kind], m.shown[kind] = mine, -1
				end
			end
			if mine and m.shown[kind] ~= x then
				m.shown[kind] = x
				for _, s in mine do
					s.p.Transparency = x == 0 and 1 or kind == "Mud" and clamp(1 - x * 1.6, .04, 1) or clamp(.8 - x * 4, .02, 1)
					if kind == "Snow" then s.w.C0 = s.home + V(0, -.12 + math.min(x, 1) * .16, 0) end -- it rises out of the metal
				end
			end
		end
	end
end
return Grime
