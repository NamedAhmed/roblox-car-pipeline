-- Every place a person can be on a car, worked out from its Config row. Missing data is measured from the body or guessed from the car's size.
-- A row may say: seat, mate, back = { spots }, ride = { spots }, more = { spots }. A spot is a point, or a table:
-- { at = point, kind = "sit", name = "MidSeat", door = "DoorRL", window = "WindowRL", eye = point, grip = point, legs = studs, gun = false }.
-- Points are in the body's own space, like seat and eye. at is the seat itself for sit and drive, the floor under the feet for ride (crouch) and stand.
local Config = require(script.Parent.Config)
local S, V = Config.S, Vector3.new
local Seats = { KINDS = { drive = true, sit = true, ride = true, stand = true } }

-- Drops lines on a hidden copy of the body: how high is the roof, the seat, the boot lid. up(x, z) is the outside, down(x, z, from) starts inside.
local function measure(look, k)
	local body = game:GetService("ReplicatedStorage"):WaitForChild("CarBodies"):WaitForChild(look.body)
	local m = body:Clone()
	m:ScaleTo(k)
	local home = CFrame.new(0, 2000, 0)
	m:PivotTo(home)
	local all, solid, names, long, wide, nose = {}, {}, {}, 0, 0, 0
	for _, p in m:GetDescendants() do
		if p:IsA("BasePart") then
			p.CanQuery, p.Anchored, p.CanCollide, p.CanTouch = true, true, false, false
			table.insert(all, p)
			if p.Name ~= "Glass" then table.insert(solid, p) end
			local on = p:GetAttribute("Part")
			if on then names[on] = true end
			long, nose = math.max(long, p.Position.Z + p.Size.Z / 2), math.min(nose, p.Position.Z - p.Size.Z / 2)
			if p.Name:find("^Wheel_R") then wide = math.max(wide, math.abs(p.Position.X) + p.Size.X / 2) end
		end
	end
	m.Parent = workspace
	local q = RaycastParams.new()
	q.FilterType = Enum.RaycastFilterType.Include
	local function drop(list, x, from, z)
		q.FilterDescendantsInstances = list
		local hit = workspace:Raycast(home * V(x, from, z), V(0, -from - 1, 0), q)
		return hit and hit.Position.Y - 2000
	end
	return { nose = nose, long = long, wide = wide, names = names, up = function(x, z) return drop(all, x, 14, z) end, flat = function(x, z) return drop(solid, x, 14, z) end, down = function(x, z, from) return drop(solid, x, from, z) end, done = function() m:Destroy() end }
end

local cache = {}
function Seats.list(look, spec)
	if cache[look.id] then return cache[look.id] end
	local k, shift = Config.fit(spec, look)
	local ok, m = pcall(measure, look, k)
	local half = (spec.wheels.track[1] / 2) * S
	if not ok then m = { nose = -look.front * k - .8 * S, long = -look.rear * k + .8 * S, wide = 0, names = {}, up = function() end, flat = function() end, down = function() end, done = function() end } end
	local wide = math.max(m.wide, half + .1 * S)
	local front, back = -look.front * k, -look.rear * k -- axles
	local names = m.names
	for n in look.moving or {} do names[n] = true end
	local function near(y, lo, hi, other) return y and y > lo and y < hi and y or other end

	-- the four usual places
	local spots = {}
	local function put(at, kind, name) if at then local t = typeof(at) == "table" and table.clone(at) or { at = at } t.kind, t.name = t.kind or kind, t.name or name table.insert(spots, t) end end
	local seat = look.seat or V(half * .5 / k * (spec.rightHand and 1 or -1), .4, (front + (back - front) * .6) / k)
	local mate = look.mate -- false: a car with one seat
	if mate == nil then mate = V(-seat.X, seat.Y, seat.Z) end
	put(seat, "drive", "DriverSeat")
	put(mate, "sit", "PassengerSeat")
	local eye = look.eye or seat + V(0, 3.1, -.25)
	local roof = m.up(seat.X * k * .5, seat.Z * k) or (eye.Y + .9) * k
	local rear = look.back or look.rearSeats -- not `rear`: that is the axle
	if rear then for n, at in rear do put(at, "sit", n == 1 and "RearSeatL" or n == 2 and "RearSeatR" or "RearSeat" .. n) end
	elseif spec.wheels.base > 2.2 and look.back ~= false then
		local z = (back - .55 * S) / k
		if z > seat.Z + 1.4 then for _, x in { -1, 1 } do put(V(math.abs(seat.X) * x, seat.Y, z), "sit", x < 0 and "RearSeatL" or "RearSeatR") end end
	end
	if look.ride then for n, at in look.ride do put(at, "ride", "Ride" .. n) end
	elseif look.ride ~= false then
		-- the first flat place behind the cabin, else the back of the roof
		local x, z, y = half * .45, nil, nil
		for d = m.long - 1, back + .2, -.25 do -- from the tail forwards, so a parcel shelf under the glass is not taken for a boot lid
			local a, b = m.flat(x, d - .4), m.flat(x, d + .4)
			if a and b and math.abs(a - b) < .35 and a < roof - .8 then z, y = d, math.max(a, b) break end
		end
		if not z then z, y = math.min(back - .4, m.long - 2), roof end
		z = math.min(z, m.long - 1)
		for n, s in { -1, 1 } do put(V(x * s, y, z) / k, "ride", "Ride" .. n) end
	end
	for n, at in look.more or {} do put(at, "sit", "Seat" .. n) end

	local list, tall = {}, nil
	for n, t in spots do
		local at = t.at * k
		local s = { name = t.name, kind = Seats.KINDS[t.kind] and t.kind or "sit", at = at + shift, side = at.X < -.05 and -1 or at.X > .05 and 1 or 0, gun = t.gun ~= false and t.kind ~= "drive", index = n }
		if s.side == 0 then s.side = n % 2 == 0 and 1 or -1 end
		local out = s.kind == "ride" or s.kind == "stand"
		local hip, look2
		if out then
			hip, look2 = at, at + V(0, 3.1, -.6)
			local g = t.grip and t.grip * k
			if not g then for z = at.Z, at.Z - 3.2, -.2 do local y = m.up(at.X, z) if y and y > at.Y + .9 then g = V(at.X, y + .05, z - .15) break end end end
			s.grip = g and g + shift
			s.floor = at.Y + shift.Y
		else
			local z = at.Z - .3
			local y = look.closed and at.Y + .85 or near(m.down(at.X, z - .3, math.max(eye.Y * k - .5, 1)), at.Y + .3, at.Y + 2, at.Y + 1) -- a sealed body: the cushion of the kit cabin
			hip = V(at.X, y, z)
			tall = tall or eye.Y * k - y -- eye above the cushion, the same for every seat
			look2 = t.eye and t.eye * k or t.kind == "drive" and eye * k or V(at.X, y + tall, z + math.min((eye.Z - seat.Z) * k + .3, .1))
			local top = m.up(at.X, look2.Z)
			if top and not t.eye and t.kind ~= "drive" then look2 = V(look2.X, math.min(look2.Y, top - .8), look2.Z) end
			local legs = t.legs or 2.3
			for _, o in spots do local gap = at.Z - o.at.Z * k if o ~= t and gap > .5 and gap < 3.5 and math.abs(o.at.X * k - at.X) < 1 and o.kind ~= "ride" then legs = math.min(legs, math.max(gap - .7, .9)) end end
			s.legs = legs
			s.floor = (look.closed and at.Y or near(m.down(at.X, z - legs, y), 0, y - .3, math.max(at.Y + .1, .3))) + shift.Y
			local row = z > seat.Z * k + 1.2 and "R" or "F"
			local lr = s.side < 0 and "L" or "R"
			s.door = t.door or (row == "R" and not names["DoorR" .. lr] and names["DoorF" .. lr] and "DoorF" or "Door" .. row) .. (t.door and "" or lr)
			s.window = t.window or "Window" .. row .. lr
			s.far = math.abs(at.X) < half * .25 -- a middle seat has no window to lean out of
			s.sill = V(s.side * wide, near(m.up(s.side * (wide - .25), z), y, y + 2.4, y + 1.5), z) + shift
		end
		s.hip, s.eye = hip + shift, look2 + shift
		s.reach = (out and V(at.X, 0, m.long + .6) or V(s.side * (wide + .5), 0, hip.Z)) + shift
		s.entry = out and s.reach or V(s.side * (wide + .75), 0, hip.Z - .3) + shift
		table.insert(list, s)
	end
	m.done()
	local t = look.trunk
	-- kept behind __index so that a loop over the list only meets seats
	setmetatable(list, { __index = { wide = wide, roof = roof + shift.Y, long = m.long + shift.Z, names = names, trunk = t and { lid = t.lid, slots = t.slots, label = t.label, at = (typeof(t.at) == "Vector3" and t.at * k or V(0, 0, t.at == "front" and m.nose - .8 or m.long + .8)) + shift } } })
	cache[look.id] = list
	return list
end

function Seats.free(car, name)
	local seat = car:FindFirstChild(name)
	return seat and seat:IsA("Seat") and not seat.Occupant and seat or nil
end
-- The seat somebody is in. On a player's own device Humanoid.SeatPart sometimes stays empty for good after sitting down (Server Authority), the seat itself is always right.
local last = setmetatable({}, { __mode = "k" })
function Seats.of(h)
	if not h then return end
	if h.SeatPart then return h.SeatPart end
	local s = last[h]
	if s and s.Parent and s.Occupant == h then return s end
	last[h] = nil
	local cars = workspace:FindFirstChild("Cars")
	if not h.Sit or not cars then return end
	for _, c in cars:GetChildren() do for _, p in c:GetChildren() do if p:IsA("Seat") and p.Occupant == h then last[h] = p return p end end end
end
-- Client, every frame. The same prediction slip switches the seat's weld off, and the person drops through the ground. Switch it back on.
function Seats.mend(folder)
	for _, c in folder:GetChildren() do
		for _, p in c:GetChildren() do
			local w = p:IsA("Seat") and p.Occupant and p:FindFirstChild("SeatWeld")
			if w and not w.Enabled then w.Enabled = true end
		end
	end
end
-- What F does for somebody on foot: the car, and a seat name or "Boot". Server and client ask the same question.
local REACH, BOOT, SLOW = 9, 6, 6 * S -- studs from a door, studs from the boot, fastest car you can climb into
function Seats.tipped(car) return car.PrimaryPart ~= nil and car.PrimaryPart.CFrame.UpVector.Y < .45 end
-- how far somebody stands from the body of a tipped car, nil when out of reach
function Seats.push(car, list, from)
	local at = car.PrimaryPart.CFrame:PointToObjectSpace(from)
	local d = V(math.max(0, math.abs(at.X) - list.wide), math.max(0, math.abs(at.Y) - 3), math.max(0, math.abs(at.Z) - list.long)).Magnitude
	return d < 6 and d or nil
end
function Seats.choose(folder, specs, from)
	local best, car, what = REACH, nil, nil
	for _, c in folder:GetChildren() do
		local root = c.PrimaryPart
		if not root or (root.Position - from).Magnitude > 24 or root.AssemblyLinearVelocity.Magnitude > SLOW then continue end
		local look = Config.byId[c:GetAttribute("Look")]
		local at = root.CFrame:PointToObjectSpace(from)
		local list = Seats.list(look, specs[look.spec])
		if Seats.tipped(c) then -- on its side or roof: nobody gets in, somebody has to push
			local d = Seats.push(c, list, from)
			if d and d < best then best, car, what = d, c, "Push" end
			continue
		end
		local function try(point, name, reach)
			local d = V(at.X - point.X, 0, at.Z - point.Z).Magnitude
			if d < best and d < reach then best, car, what = d, c, name end
		end
		for _, s in list do if (s.door or s.kind == "drive" or not list.trunk) and Seats.free(c, s.name) then try(s.reach, s.name, REACH) end end
		if list.trunk then try(list.trunk.at, "Boot", BOOT) end
	end
	if car and what ~= "Boot" and what ~= "Push" and Seats.free(car, "DriverSeat") then what = "DriverSeat" end -- an empty wheel comes first, whichever door you are at. V changes seat
	return car, what
end
return Seats
