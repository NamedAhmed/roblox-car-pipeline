-- Turns a short car file (kit/cars) into the full row everything else reads. A file says only what is special about its car.
-- Never put a car's name in here or in any system: add a field instead, so every car can use it.
local Define = {}
local V = Vector3.new

-- doors = "swing" | "gull" | "scissor" | "slide" | false. How a door mesh moves, worked out from its own box, so any car can wear any kind.
Define.doors = {
	gull = function(side, at, size) return { pivot = V(side * (math.abs(at.X) - size.X / 2), at.Y + size.Y / 2, at.Z), axis = V(0, 0, side), open = 78, speed = 1.3 } end,
	scissor = function(_, at, size) return { pivot = V(at.X, at.Y - size.Y / 4, at.Z - size.Z / 2), axis = V(-1, 0, 0), open = 72, speed = 1.3 } end,
	slide = function(side, at, size) return { pivot = at, slide = V(side * .35, 0, size.Z * .92), speed = 1.2 } end,
}
local DOORS = { DoorFL = -1, DoorFR = 1, DoorRL = -1, DoorRR = 1 }

-- seats = 1 (driver only), 2, 4 or more. A list of spots works too: seats = { drive, passenger, ... } in model studs.
local function seats(c)
	if c.closed then c.eye = nil end -- the Blender tools put it over the bonnet; systems/Cockpit gives sealed bodies a real cabin
	local n = c.seats
	if type(n) == "table" then
		c.seat, c.mate, c.more = n[1], n[2] or false, { table.unpack(n, 3) }
		c.back = c.back or false
	elseif n == 1 then c.mate, c.back = false, false
	elseif n == 2 or n == 3 then c.back = false end
	local base = c.front - c.rear
	c.seat = c.seat or V(-base * .145, .4, base * .6 - c.front)
	if n == 1 and c.middle then c.seat = V(0, c.seat.Y, c.seat.Z) end
	if c.mate == nil then c.mate = V(-c.seat.X, c.seat.Y, c.seat.Z) end
	if n == 3 then c.more = c.more or { V(0, c.seat.Y, c.seat.Z) } end
	c.eye = c.eye or c.seat + V(0, 3.05, -.2)
end

-- trunk = false | { lid = "Boot", at = "rear" | "front" | point, slots = 6, label = "Boot" }. No lid: it is simply reached into.
local function trunk(c)
	local t = c.trunk
	if t == false then return end
	t = t and table.clone(t) or {}
	if t.lid == nil then t.lid = c.moving.Boot and "Boot" end
	if t.lid and not c.moving[t.lid] then t.lid = nil end
	t.at = t.at or (t.lid == "Bonnet" and "front" or "rear")
	t.label = t.label or (t.lid == "Bonnet" and "front boot" or "boot")
	if not t.slots then
		local b = t.lid and c.box and c.box[t.lid]
		t.slots = b and math.clamp(math.round(b[2].X * b[2].Y * b[2].Z / 8), 2, 12) or 4
	end
	t.slots = math.clamp(t.slots, 1, 16)
	c.trunk = t
end

-- rig = { joints = { name = { part, on, pivot, axis or slide, range, speed, control } }, tools = {...} }. See kit/Rigs.
local function rig(c)
	if not c.rig then return end
	for name, j in c.rig.joints or {} do
		local part = j.part or name
		c.moving[part] = { pivot = j.pivot, axis = j.axis or not j.slide and V(1, 0, 0) or nil, slide = j.slide, open = 1, speed = j.speed or 30, on = j.on, joint = name }
	end
end

function Define.fill(c, kit)
	c.spec = c.spec or c.id
	c.body = c.body or c.id:lower()
	local file = kit:FindFirstChild(c.parts or "Parts" .. c.id) -- measured by the Blender tools
	for k, v in file and require(file) or {} do if c[k] == nil then c[k] = v end end
	c.moving = table.clone(c.moving or {})
	assert(c.front and c.rear and c.r, c.id .. ": needs front, rear and r (axles and wheel radius in model studs)")
	local make = Define.doors[c.doors]
	for name, side in DOORS do
		if c.doors == false then c.moving[name] = nil
		elseif make and c.box and c.box[name] and c.moving[name] then c.moving[name] = make(side, c.box[name][1], c.box[name][2]) end
	end
	seats(c)
	trunk(c)
	rig(c)
	local spots = require(kit:WaitForChild("Cabins"))[c.body] -- measured lamp and switch spots, if anybody measured them
	c.spots = c.spots or spots
	if c.paint == nil then c.paint = Color3.fromRGB(150, 152, 155) end
end
return Define
