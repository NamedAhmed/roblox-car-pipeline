-- A car on its side or roof stays there until somebody gets out, stands beside it and holds F. Heavy cars are slow to move, more people make it easy.
local Players, RS = game:GetService("Players"), game:GetService("ReplicatedStorage")
local Kit = RS:WaitForChild("CarKit")
local Seats, Rules = require(Kit:WaitForChild("Seats")), require(Kit:WaitForChild("Rules"))
local Recover = {}
local api
local V = Vector3.new
local tired = {} -- player -> seconds of pushing so far
local going = {} -- car -> { axis, force }: keeps the side of the first push until the car is up

function Recover.start(a) api = a Players.PlayerRemoving:Connect(function(p) tired[p] = nil end) end
function Recover.step(dt)
	if Rules.flip ~= "hand" then return end
	local pushed = {}
	for _, p in Players:GetPlayers() do
		local ctx = p:FindFirstChild(api.Sim.CONTEXT)
		local key = ctx and ctx:FindFirstChild("Door")
		local char = p.Character
		local r = key and key:GetState() == true and not api.seatOf(char) and char and char:FindFirstChild("HumanoidRootPart")
		local car = r and Recover.near(r.Position)
		if car then
			tired[p] = (tired[p] or 0) + dt
			pushed[car] = pushed[car] or { n = 0, from = r.Position }
			pushed[car].n += math.min(1, tired[p] / .4) -- lean in first
		else tired[p] = nil end
		if char and char:GetAttribute("Pushing") ~= (car ~= nil or nil) then char:SetAttribute("Pushing", car ~= nil or nil) end
	end
	for car in going do if not car.Parent or not pushed[car] and car.PrimaryPart.CFrame.UpVector.Y > .45 then going[car] = nil end end
	for car, q in pushed do
		local root = car.PrimaryPart
		local cf = root.CFrame
		local mass = api.Sim.spec(root).mass
		local g = going[car]
		if not g then
			local flat = V(cf.LookVector.X, 0, cf.LookVector.Z)
			local along = flat.Magnitude > .2 and flat.Unit or V(1, 0, 0)
			-- on its side: the short way up. On its roof: away from whoever pushes
			local turn = cf.UpVector.Y > -.6 and cf.UpVector:Cross(Vector3.yAxis) or Vector3.yAxis:Cross(root.Position - q.from)
			g = { axis = along * (turn:Dot(along) < 0 and -1 or 1) }
			going[car] = g
		end
		if root.Anchored then root.Anchored = false end
		root:SetAttribute("quiet", 0)
		local up = cf.UpVector.Y
		local speed = (up > .7 and .5 or 1.5) * math.clamp(1500 / mass, .45, 1.4) ^ .5 * math.min(q.n * Rules.push, 2.5) ^ .5
		local w = root.AssemblyAngularVelocity
		local now = w:Dot(g.axis)
		root.AssemblyAngularVelocity = w + g.axis * math.clamp(speed - now, -.4, .4)
		-- it turns about the edge it lies on, so its middle has to rise
		local v = root.AssemblyLinearVelocity
		if up < .4 and v.Y < 2.4 then root.AssemblyLinearVelocity = V(v.X * .9, v.Y + workspace.Gravity * dt * .75, v.Z * .9) end
	end
end
function Recover.near(from)
	local best, car = 6, nil
	for _, c in api.folder:GetChildren() do
		local root = c.PrimaryPart
		local look = api.Config.byId[c:GetAttribute("Look")]
		local far = root and (root.Position - from).Magnitude < 30 and Seats.push(c, Seats.list(look, api.Sim.specs[look.spec]), from) or 99
		if far <= best and Seats.tipped(c) then
			local any = false
			for _, s in c:GetChildren() do if s:IsA("Seat") and s.Occupant then any = true end end
			if not any then best, car = far, c end
		end
		if far < 6.1 and going[c] and root.CFrame.UpVector.Y < .93 then return c end -- keep hold until it stands
	end
	return car
end
return Recover
