-- The server's side of every shot: is this person really leaning out with a gun, and what did the bullet hit. Workspace attribute Guns = false switches it all off.
local Players, RS = game:GetService("Players"), game:GetService("ReplicatedStorage")
local Kit = RS:WaitForChild("CarKit")
local List, S = require(Kit:WaitForChild("Guns")), require(Kit.Config).S
local Guns = {}
local ray = RaycastParams.new()
ray.CollisionGroup = "Shot"
local V = Vector3.new

local function wheel(api, own, from, dir, far) -- wheels hang below the solid shell, so look for them by hand
	local best, car, at = far, nil, nil
	for _, c in api.folder:GetChildren() do
		local root = c.PrimaryPart
		if c ~= own and root then
			local spec = api.Sim.specs[c:GetAttribute("Spec")]
			local W = spec.wheels
			local o, d = root.CFrame:PointToObjectSpace(from), root.CFrame:VectorToObjectSpace(dir)
			if math.abs(d.X) > .02 then
				for n = 1, 4 do
					local x = (W.track[n < 3 and 1 or 2] / 2 + .1) * S * (o.X < 0 and -1 or 1)
					if (n % 2 == 1) ~= (x < 0) then continue end
					local z = (n < 3 and -W.base * (1 - W.front) or W.base * W.front) * S
					local t = (x - o.X) / d.X
					local p = o + d * t
					if t > 0 and t < best + .6 and V(0, p.Y - (W.radius - spec.cg) * S, p.Z - z).Magnitude < W.radius * S * 1.05 then best, car, at = t, c, root.CFrame * p end
				end
			end
		end
	end
	return car, at
end
function Guns.start(api)
	local e = Instance.new("RemoteEvent")
	e.Name, e.Parent = "Shot", RS
	local states = {}
	Players.PlayerRemoving:Connect(function(p) states[p] = nil end)
	e.OnServerEvent:Connect(function(p, from, dir)
		if workspace:GetAttribute("Guns") == false or typeof(from) ~= "Vector3" or typeof(dir) ~= "Vector3" or from ~= from or dir ~= dir or math.abs(dir.Magnitude - 1) > .01 then return end
		local people = api.systems.People
		local seat, list, car = people.leaning(p)
		if not seat or not seat.gun then return end
		local gun, now = List[1], os.clock()
		local st = states[p] or { next = 0, shots = 0 }
		states[p] = st
		if now < st.next then return end
		local root = car.PrimaryPart
		-- the shooter sees the car where it was a moment ago, so allow for its speed
		local home = seat.window and V(seat.side * list.wide, seat.eye.Y, seat.hip.Z) or seat.eye
		if (from - root.CFrame * home).Magnitude > 4.5 + root.AssemblyLinearVelocity.Magnitude * .3 then return end
		if seat.window and root.CFrame:VectorToObjectSpace(dir).X * seat.side < -.35 then return end -- not through your own roof
		st.shots += 1
		st.next = now + gun.gap * .8
		if st.shots >= gun.mag then st.shots, st.next = 0, now + gun.reload * .85 end
		local skip = { car, p.Character }
		for _, q in Players:GetPlayers() do local s = api.seatOf(q.Character) if s and s.Parent == car then table.insert(skip, q.Character) end end
		ray.FilterDescendantsInstances = skip
		local hit = workspace:Raycast(from, dir * gun.range, ray)
		local rim, at = wheel(api, car, from, dir, hit and hit.Distance or gun.range)
		local pos, part = hit and hit.Position, hit and hit.Instance
		local target = rim
		if rim then pos, part = at, rim.PrimaryPart
		elseif hit then
			local m = part:FindFirstAncestorOfClass("Model")
			if m and m.Parent == api.folder then
				target = m
				local inside = {} -- people behind the glass
				for _, q in Players:GetPlayers() do local s = api.seatOf(q.Character) if s and s.Parent == m then table.insert(inside, q.Character) end end
				if #inside > 0 then
					ray.FilterType, ray.FilterDescendantsInstances = Enum.RaycastFilterType.Include, inside
					local body = workspace:Raycast(from, dir * (hit.Distance + 8), ray)
					ray.FilterType = Enum.RaycastFilterType.Exclude
					local h = body and body.Instance:FindFirstAncestorOfClass("Model"):FindFirstChildOfClass("Humanoid")
					if h then h:TakeDamage(gun.damage * .6) end
				end
			end
		end
		if part then
			local damage, world = api.systems.Damage, api.systems.World
			local body = part.Parent
			local h = not target and (body:FindFirstChildOfClass("Humanoid") or body.Parent and body.Parent:FindFirstChildOfClass("Humanoid"))
			if h then h:TakeDamage(gun.damage * (part.Name == "Head" and 1.8 or 1))
			elseif target then if damage and damage.hit then damage.hit(target, pos, dir, gun.strength, p) end
			elseif world and world.hit then world.hit(part, pos, dir, gun.strength, p) end
			p:SetAttribute("LastHit", target and target.Name or part.Name)
		end
		for _, q in Players:GetPlayers() do if q ~= p then e:FireClient(q, p, from + dir * (hit and hit.Distance or gun.range)) end end
	end)
end
return Guns
