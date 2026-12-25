-- Who sits where. F picks the nearest door, V the next free seat, F or a jump gets you out at a safe spot. Seats come from kit/Seats.
local Players, RS = game:GetService("Players"), game:GetService("ReplicatedStorage")
local Kit = RS:WaitForChild("CarKit")
local Seats, Config = require(Kit:WaitForChild("Seats")), require(Kit.Config)
local S, V = Config.S, Vector3.new
local People = {}
local api
local doors, windows, states = {}, {}, {} -- doors to shut soon, windows people lean out of, one record per player

function People.info(seat) -- the row from kit/Seats behind a Seat
	local car = seat and seat.Parent
	local look = car and Config.byId[car:GetAttribute("Look")]
	if not look then return end
	local list = Seats.list(look, api.Sim.specs[look.spec])
	return list[seat:GetAttribute("Index")], list, car
end
function People.build(car, root, look, spec) -- called by Garage for every new car
	for _, s in Seats.list(look, spec) do
		local seat = Instance.new("Seat")
		seat.Name, seat.Size, seat.Transparency, seat.CanCollide, seat.CanTouch, seat.Massless, seat.CollisionGroup = s.name, V(1.4, .4, 1.4), 1, false, false, true, "Car"
		seat.CFrame = root.CFrame * CFrame.new(s.at)
		seat:SetAttribute("Index", s.index)
		seat:SetAttribute("Kind", s.kind)
		seat.Parent = car
		local c = Instance.new("WeldConstraint") c.Part0, c.Part1, c.Parent = root, seat, seat
	end
end

local function open(car, name, to)
	local cabin = api.systems.Cabin
	if cabin and cabin.open then cabin.open(car, name, to) else car:SetAttribute("Open_" .. name, to) end
end
local function swing(car, name, hold) -- opens now, shuts by itself. hold: seconds, long enough for the drawn person to get through
	if not name or car:GetAttribute("Broken_" .. name) then return end
	open(car, name, 1)
	for _, d in doors do if d.car == car and d.name == name then d.at, d.hold = os.clock(), hold return end end
	table.insert(doors, { car = car, name = name, at = os.clock(), hold = hold })
end
local function group(char, name) for _, p in char:GetDescendants() do if p:IsA("BasePart") then p.CollisionGroup = name end end end
local function seatOf(char) local h = char and char:FindFirstChildOfClass("Humanoid") return h and h.SeatPart, h end
local function state(p) local s = states[p] if not s then s = { since = 0, off = 0 } states[p] = s end return s end

-- a spot to stand: own side first, then the other side, behind, in front, and on top of everything if all are blocked
local over = OverlapParams.new()
over.CollisionGroup, over.RespectCanCollide = "Person", true
local ray = RaycastParams.new()
ray.CollisionGroup = "Person"
local function exits(root, seat, info, list, char, tall)
	local flat = V(root.CFrame.LookVector.X, 0, root.CFrame.LookVector.Z)
	local ahead = flat.Magnitude > .2 and flat.Unit or V(0, 0, -1)
	local right = ahead:Cross(Vector3.yAxis)
	local mine = seat.Position - root.Position
	local side = mine:Dot(right) < 0 and -1 or 1 -- upside down your own side is still the side you hang on
	local along = math.clamp(mine:Dot(ahead), -9, 9)
	local out = list.wide + 2.1
	local back = -(list.long + 2.6)
	local tries = info.kind == "ride" and { { 0, back }, { side * out, back + 4 }, { -side * out, back + 4 } } or {}
	for _, t in { { side * out, along }, { side * out, along - 3.5 }, { side * out, along + 3.5 }, { -side * out, along }, { -side * out, along - 3.5 }, { 0, back }, { 0, -back } } do table.insert(tries, t) end
	over.FilterType, over.FilterDescendantsInstances = Enum.RaycastFilterType.Exclude, { char }
	local skip = { char, root.Parent }
	for _, c in api.folder:GetChildren() do for _, s in c:GetChildren() do if s:IsA("Seat") and s.Occupant then table.insert(skip, s.Occupant.Parent) end end end
	ray.FilterDescendantsInstances = skip
	for _, t in tries do
		local at = root.Position + right * t[1] + ahead * t[2]
		if workspace:Raycast(root.Position + V(0, 1, 0), at - root.Position, ray) then continue end -- a wall is between
		local floor = workspace:Raycast(at + V(0, 3, 0), V(0, -16, 0), ray)
		if not floor or floor.Normal.Y < .5 then continue end
		local stand = floor.Position + V(0, tall + .15, 0)
		if #workspace:GetPartBoundsInBox(CFrame.new(stand + V(0, .3, 0)), V(2.2, tall * 1.4, 2.2), over) == 0 then return CFrame.lookAlong(stand, ahead) end
	end
	return CFrame.lookAlong(root.Position + V(0, 5 + tall, 0), ahead)
end
local function endLean(p, char)
	local w = windows[p]
	if w then
		windows[p] = nil
		local other = false
		for _, o in windows do if o.car == w.car and o.name == w.name then other = true end end
		if not other and w.car.Parent and not w.was then open(w.car, w.name, 0) end
	end
	if char and char:GetAttribute("Lean") then char:SetAttribute("Lean", nil) end
end
local function leave(p)
	local char = p.Character
	local seat, h = seatOf(char)
	if not seat then return end
	local info, list, car = People.info(seat)
	local root = car and car:FindFirstChild("Root")
	local st = state(p)
	endLean(p, char)
	st.off = os.clock()
	h:SetStateEnabled(Enum.HumanoidStateType.Jumping, true)
	local tall = h.HipHeight + (h.RootPart and h.RootPart.Size.Y / 2 or 1)
	local speed = root and root.AssemblyLinearVelocity or Vector3.zero
	local to = info and root and exits(root, seat, info, list, char, tall)
	if info and info.door then swing(car, info.door, .85) end
	h.Sit = false
	local w = seat:FindFirstChild("SeatWeld")
	if w then w:Destroy() end -- else the move below pulls on the car
	task.wait()
	if not char.Parent then return end
	if to then
		char:PivotTo(to)
		if h.RootPart then h.RootPart.AssemblyLinearVelocity = V(speed.X, 0, speed.Z) * .8 end
	end
	group(char, "Person") -- at once: a Rider falls through the ground
end
local function sit(p, char, h, seat, info)
	h:SetStateEnabled(Enum.HumanoidStateType.Jumping, false) -- Space is the handbrake, not a way out of the seat
	group(char, "Rider")
	seat:Sit(h)
end
local free = Seats.free
-- name is optional: without it you get the first free place, the driver's first
local function enter(p, car, name)
	local char = p.Character
	local seat, h = seatOf(char)
	if not h or h.Health <= 0 or not car then return end
	if seat then leave(p) task.wait(.1) end
	local look = Config.byId[car:GetAttribute("Look")]
	for _, s in Seats.list(look, api.Sim.specs[look.spec]) do
		if not name or s.name == name then
			local st = free(car, s.name)
			if st then
				if s.door then task.delay(.22 * (workspace:GetAttribute("SlowPeople") or 1), swing, car, s.door, .95) end -- once the hand is on it
				sit(p, char, h, st, s)
				return true
			end
		end
	end
end
local function swap(p)
	local char = p.Character
	local seat, h = seatOf(char)
	local info, list, car = People.info(seat)
	if not info or char:GetAttribute("Swap") then return end
	for n = 1, #list - 1 do
		local s = list[(info.index + n - 1) % #list + 1]
		local to = (s.kind == "drive" or s.kind == "sit") and free(car, s.name)
		if to then
			endLean(p, char)
			char:SetAttribute("Swap", true) -- tells the drawing side this is not a goodbye
			h.Sit = false
			local w = seat:FindFirstChild("SeatWeld")
			if w then w:Destroy() end
			task.wait()
			if char.Parent and h.Health > 0 then sit(p, char, h, not to.Occupant and to or seat, not to.Occupant and s or info) end
			task.wait(.2)
			char:SetAttribute("Swap", nil)
			return
		end
	end
end
local function door(p)
	if seatOf(p.Character) then leave(p) return end
	local r = p.Character and p.Character:FindFirstChild("HumanoidRootPart")
	if not r then return end
	local car, what = Seats.choose(api.folder, api.Sim.specs, r.Position)
	if what == "Push" then return -- held down, see systems/Recover
	elseif what == "Boot" then api.systems.Trunk.toggle(car)
	elseif car then enter(p, car, what) end
end
-- jumping onto the back lets you ride there
local function board(p, st)
	local char = p.Character
	local seat, h = seatOf(char)
	local r = h and h.RootPart
	if seat or not r or h.Health <= 0 or os.clock() - st.off < 1.2 then return end
	for _, c in api.folder:GetChildren() do
		local root = c.PrimaryPart
		if root and (root.Position - r.Position).Magnitude < 18 and not c:GetAttribute("TrunkOpen") and root.CFrame.UpVector.Y > .6 then
			local look = Config.byId[c:GetAttribute("Look")]
			local at = root.CFrame:PointToObjectSpace(r.Position)
			local feet = at.Y - h.HipHeight - r.Size.Y / 2
			local best, name = 2.6, nil
			for _, s in Seats.list(look, api.Sim.specs[look.spec]) do
				if (s.kind == "ride" or s.kind == "stand") and free(c, s.name) and feet > s.at.Y - .5 and feet < s.at.Y + 2.5 then
					local d = V(at.X - s.at.X, 0, at.Z - s.at.Z).Magnitude
					if d < best then best, name = d, s.name end
				end
			end
			if name and (r.AssemblyLinearVelocity - root.AssemblyLinearVelocity).Magnitude < 14 * S then enter(p, c, name) return end
		end
	end
end

function People.start(a)
	api = a
	a.enter, a.leave, a.seatOf, a.swap = enter, leave, seatOf, swap
	local e = Instance.new("RemoteEvent")
	e.Name, e.Parent = "Look", RS
	-- where somebody looks, seen from the car: x yaw, y pitch. Only for show and never trusted for a hit. On the player, not the character: a change there makes Roblox replay the car
	e.OnServerEvent:Connect(function(p, v)
		local st, now = state(p), os.clock()
		if typeof(v) ~= "Vector3" or v ~= v or now - (st.look or 0) < .06 then return end
		st.look = now
		local char = p.Character
		if seatOf(char) then p:SetAttribute("Look", V(math.clamp(v.X, -math.pi, math.pi), math.clamp(v.Y, -1.2, 1.2), 0)) end
	end)
	Players.PlayerRemoving:Connect(function(p) endLean(p) states[p] = nil end)
end
local tick = 0
function People.step(dt)
	tick += 1
	local now = os.clock()
	for n = #doors, 1, -1 do
		local d = doors[n]
		local root = d.car.Parent and d.car.PrimaryPart
		if not root or now - d.at > d.hold * (workspace:GetAttribute("SlowPeople") or 1) or now - d.at > .15 and root.AssemblyLinearVelocity.Magnitude > 2.5 * S then
			table.remove(doors, n)
			if root then open(d.car, d.name, 0) end
		end
	end
	for _, p in Players:GetPlayers() do
		local st = state(p)
		local go, jump, next = api.pressed(p, "Door"), api.pressed(p, "Hand"), api.pressed(p, "Swap") -- read every step, or an old press comes back later
		local char = p.Character
		local seat, h = seatOf(char)
		if go then task.spawn(door, p) continue end
		if not seat then
			if st.seat and not (char and char:GetAttribute("Swap")) then -- however you lost the seat, you end up solid
				st.seat = nil
				if h and h.Health > 0 then
					h:SetStateEnabled(Enum.HumanoidStateType.Jumping, true)
					group(char, "Person")
				end
				endLean(p, char)
			end
			if tick % 6 == 0 then board(p, st) end
			continue
		end
		local info, _, car = People.info(seat)
		if not info then continue end
		if st.seat ~= seat then st.seat, st.since = seat, now end
		local ride = info.kind == "ride" or info.kind == "stand"
		if next then task.spawn(swap, p) continue end
		if jump and ride and now - st.since > .5 then task.spawn(leave, p) continue end
		-- leaning out: the key itself is read here, so no client can claim it
		local c = p:FindFirstChild(api.Sim.CONTEXT)
		local key = c and c:FindFirstChild("Lean")
		local want = info.kind ~= "drive" and not info.far and key ~= nil and key:GetState() == true and now - st.since > .4
		if want ~= (char:GetAttribute("Lean") == true) then
			if want then
				char:SetAttribute("Lean", true)
				st.leaned = now
				if info.window and info.door then
					windows[p] = { car = car, name = info.window, was = (car:GetAttribute("Open_" .. info.window) or 0) > .5 }
					for q, o in windows do if q ~= p and o.car == car and o.name == info.window then windows[p].was = o.was end end
					open(car, info.window, 1)
				end
			else endLean(p, char) end
		end
	end
end
function People.leaning(p) -- for Guns: the seat row, its list and car, once somebody is really out of the window
	local st = states[p]
	local char = p.Character
	if not (st and char and char:GetAttribute("Lean") and os.clock() - (st.leaned or 0) > .15) then return end
	return People.info((seatOf(char)))
end
return People
