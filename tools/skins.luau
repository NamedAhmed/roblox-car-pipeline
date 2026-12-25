-- python tools/skins.py [body ...]   Edit mode. Shapes the thin skins of mud and snow for each body with rays and uploads them, so nothing has to be made while the game runs.
-- Result: ReplicatedStorage.CarSkins.<body>.Mud1..3 and .Snow, attribute At = middle in the body's own studs.
local AssetService, RS = game:GetService("AssetService"), game:GetService("ReplicatedStorage")
local V, C, clamp, noise = Vector3.new, Color3.new, math.clamp, math.noise
local MUD = C(.36, .27, .18)
local ray = RaycastParams.new()
ray.FilterType = Enum.RaycastFilterType.Include
local function copyOf(body) -- a hidden copy of the body, high above the map, that only the rays see
	local m, up = Instance.new("Model"), V(0, 3200, 0)
	for _, p in body:GetChildren() do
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
	e:RemoveUnused()
	if not any then return end
	local mid = e:GetCenter()
	for _, id in e:GetVertices() do e:SetPosition(id, e:GetPosition(id) - mid) end
	return e, mid
end
return function(row, body, kinds)
	kinds = kinds or { "Snow", "Mud", "Twin", "Single", "Sides" }
	local home = RS:FindFirstChild("CarSkins") or Instance.new("Folder")
	home.Name, home.Parent = "CarSkins", RS
	local folder = home:FindFirstChild(body.Name) or Instance.new("Folder")
	folder.Name = body.Name
	for _, q in folder:GetChildren() do if table.find(kinds, (q.Name:match("^%a+"))) then q:Destroy() end end
	local said = {}
	for _, kind in kinds do
		local m, up = copyOf(body)
		local box, size = m:GetBoundingBox()
		local mid, h = box.Position - up, size / 2
		local out = {}
		local function keep(e, at) if e then table.insert(out, { e = e, at = at }) end end
			if kind == "Snow" then
				keep(skin(m, up, 18, 34, function(a, b) return V(mid.X + (a * 2 - 1) * h.X * .97, mid.Y + h.Y + 2, mid.Z + (b * 2 - 1) * h.Z * .97), V(0, -size.Y - 2, 0) end,
					function(p, hit) return hit.Normal.Y > .55 and p.Y > mid.Y - h.Y * .45 and clamp((hit.Normal.Y - .55) * 3, 0, 1) * (.75 + noise(p.X * .8, p.Z * .8) * .5) or 0 end, C(.95, .97, 1), .16))
			elseif kind == "Twin" or kind == "Single" then -- painted stripes over the top, from nose to tail
				for _, x in kind == "Twin" and { -.34, .34 } or { 0 } do
					local w = kind == "Twin" and .2 or .42
					keep(skin(m, up, 3, 90, function(a, b) return V(mid.X + x + (a * 2 - 1) * w, mid.Y + h.Y + 2, mid.Z + (b * 2 - 1) * h.Z * .985), V(0, -size.Y - 2, 0) end,
						function(p, hit) return hit.Instance.Name ~= "Glass" and hit.Instance.Name ~= "Head" and hit.Normal.Y > .35 and p.Y > mid.Y - h.Y * .5 and 1 or 0 end, C(1, 1, 1), .02))
				end
			elseif kind == "Sides" then
				for _, side in { -1, 1 } do
					keep(skin(m, up, 70, 2, function(a, b) return V(mid.X + side * (h.X + 1), mid.Y - h.Y * .28 + (b - .5) * .28, mid.Z + (a * 2 - 1) * h.Z * .9), V(-side * (h.X + 1), 0, 0) end,
						function(p, hit) return math.abs(hit.Normal.X) > .5 and math.abs(p.X - mid.X) > h.X * .6 and 1 or 0 end, C(1, 1, 1), .02))
				end
			else
				local low, tall = mid.Y - h.Y, size.Y
				local function dirty(p) -- thick at the bottom and behind the wheels, broken up by noise
					local back = 0
					for _, z in { -row.front, -row.rear } do local d = p.Z - z if d > 0 then back = math.max(back, 1 - d / 3) end end
					local y = (p.Y - low) / tall
					return clamp((1 - y * (2.2 - back)) * 1.1 + noise(p.X * 1.4, p.Y * 1.4, p.Z * 1.4) * .9, 0, 1)
				end
				for _, side in { -1, 1 } do
					keep(skin(m, up, 30, 9, function(a, b) return V(mid.X + side * (h.X + 1), low + b * tall * .72 + .05, mid.Z + (a * 2 - 1) * h.Z * .97), V(-side * (h.X + 1), 0, 0) end, dirty, MUD, .03))
				end
				keep(skin(m, up, 14, 9, function(a, b) return V(mid.X + (a * 2 - 1) * h.X * .95, low + b * tall * .72 + .05, mid.Z + h.Z + 1), V(0, 0, -h.Z) end, dirty, MUD, .03))
			end
		m:Destroy()
		for n, q in out do
			local result, id = AssetService:CreateAssetAsync(q.e, Enum.AssetType.Mesh, { Name = body.Name .. " " .. kind .. n, Description = "Car Pipeline skin", CreatorId = game.CreatorId, CreatorType = Enum.AssetCreatorType.User })
			if result ~= Enum.CreateAssetResult.Success then table.insert(said, kind .. n .. " " .. tostring(result)) continue end
			local p = AssetService:CreateMeshPartAsync(Content.fromAssetId(id), { CollisionFidelity = Enum.CollisionFidelity.Box, RenderFidelity = Enum.RenderFidelity.Performance })
			p.Name, p.CanCollide, p.CanQuery, p.CanTouch, p.Massless, p.CastShadow, p.DoubleSided = kind .. n, false, false, false, true, false, true
			p.Material = kind == "Snow" and Enum.Material.Snow or kind == "Mud" and Enum.Material.Mud or Enum.Material.SmoothPlastic
			p:SetAttribute("At", q.at)
			p.Anchored, p.Parent = true, folder
			q.e:Destroy()
			table.insert(said, ("%s%d %.1f %.1f %.1f"):format(kind, n, p.Size.X, p.Size.Y, p.Size.Z))
		end
	end
	folder.Parent = home
	return body.Name .. ": " .. table.concat(said, ", ")
end
