-- Working vehicles: anything with arms, turrets, blades, legs or tools. A car file says what it has, nothing here knows a vehicle by name.
--
-- rig = {
--   joints = {                                 -- each one is a mesh group with Part = its name, drawn exactly like a door
--     Turret = { pivot = V(0, 6, 0), axis = V(0, 1, 0), speed = 40, aim = "yaw" },              -- follows where the driver looks
--     Barrel = { on = "Turret", pivot = V(0, 7, -2), axis = V(1, 0, 0), range = { -8, 25 }, aim = "pitch" },
--     Boom   = { pivot = ..., axis = V(1, 0, 0), range = { -10, 65 }, speed = 22, stick = "Lift" },  -- moved by a pair of keys
--     Arm    = { on = "Boom", ..., slide = V(0, 0, -1), range = { 0, 6 }, speed = 3 },               -- slides, in studs
--   },
--   tools = { { kind = "cannon", on = "Barrel", at = V(0, 7, -12), every = 3, power = 30 } },
--   work = true,                               -- R changes between driving and working. Leave it out and the joints work while you drive
-- }
-- tracks = {} in the facts file makes it steer like a tank. seats, trunk, cabin, sound and damage work as on any car.
-- Angles are degrees, the truth is the car attribute Rig_<joint>, written by the server only.
local Rigs = {}
local V = Vector3.new

-- What moves a joint by hand: two actions from kit/Actions, the first makes it go up. In work mode the driving keys are free, so they are used too.
Rigs.sticks = {
	Lift = { "Throttle", "Brake" }, Swing = { "SteerRight", "SteerLeft" }, Reach = { "GearUp", "GearDown" }, Curl = { "Right", "Left" },
}
function Rigs.clamp(j, a) return j.range and math.clamp(a, j.range[1], j.range[2]) or a end
function Rigs.start(j) return Rigs.clamp(j, j.start or 0) end
-- one step of one joint: from where it is towards where it is asked to go, never faster than its speed
function Rigs.move(j, now, stick, aim, dt)
	local speed = (j.speed or 30) * dt
	if aim then
		local d = aim - now
		if not j.range then d = (d + 180) % 360 - 180 end -- a turret takes the short way round
		return Rigs.clamp(j, now + math.clamp(d, -speed, speed))
	end
	return Rigs.clamp(j, now + stick * speed)
end
-- Where something fixed to a joint is, in the model's own space: walks up the chain. angles: { joint = degrees or studs }
function Rigs.frame(rig, joint, angles)
	local cf = CFrame.identity
	local seen = 0
	while joint do
		local j = assert(rig.joints[joint], "rig: no joint called " .. joint)
		local a = angles[joint] or 0
		cf = (j.slide and CFrame.new(j.slide * a) or CFrame.new(j.pivot) * CFrame.fromAxisAngle(j.axis.Unit, math.rad(a)) * CFrame.new(-j.pivot)) * cf
		joint = j.on
		seen += 1
		assert(seen < 20, "rig: joints hang on each other in a circle")
	end
	return cf
end
-- Finds mistakes before the game does. Returns a list of plain sentences, empty when all is well.
function Rigs.check(rig)
	local bad = {}
	for name, j in rig.joints or {} do
		if not j.slide and (not j.pivot or not j.axis) then table.insert(bad, name .. " needs a pivot and an axis, or a slide") end
		if j.on and not rig.joints[j.on] then table.insert(bad, name .. " hangs on " .. j.on .. ", which does not exist") end
		if j.stick and not Rigs.sticks[j.stick] then table.insert(bad, name .. ": no stick called " .. j.stick) end
		if j.range and j.range[1] > j.range[2] then table.insert(bad, name .. ": range is the wrong way round") end
		if j.aim and j.aim ~= "yaw" and j.aim ~= "pitch" then table.insert(bad, name .. ": aim is yaw or pitch") end
	end
	for n, t in rig.tools or {} do
		if t.on and not (rig.joints and rig.joints[t.on]) then table.insert(bad, "tool " .. n .. " sits on " .. t.on .. ", which does not exist") end
		if typeof(t.at) ~= "Vector3" and type(t.at) ~= "vector" then table.insert(bad, "tool " .. n .. " needs a point, at") end
	end
	return bad
end
return Rigs
