-- Dust, mud and snow on cars. Dust tints the paint. Mud and snow are thin skins made once per body by tools/skins.py. A body without them only gets the tint.
local RS = game:GetService("ReplicatedStorage")
local Grime = {}
local V, C, clamp = Vector3.new, Color3.new, math.clamp
local DUST, NEAR = C(.74, .62, .47), 170 -- studs: skins are not drawn further away
local api
local cars = {} -- v -> { base = { part = colour }, last, skins }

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
local clock, skins = 0, nil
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
			if x > 0 and not mine then
				skins = skins or RS:FindFirstChild("CarSkins")
				mine = {}
				local folder = skins and skins:FindFirstChild(v.look.body)
				for _, q in folder and folder:GetChildren() or {} do
					if q.Name:sub(1, #kind) == kind then
						local p = q:Clone()
						p.Size *= v.k
						p.Anchored = false
						local w = Instance.new("Weld")
						w.Part0, w.Part1, w.C0, w.Parent = v.body, p, CFrame.new(q:GetAttribute("At") * v.k), p
						p.Parent = v.model
						table.insert(mine, { p = p, w = w, home = w.C0 })
					end
				end
				m.skins[kind], m.shown[kind] = mine, -1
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
