-- Driving camera. The mouse looks around at any time, scroll zooms, and it settles back behind the car once you leave it alone.
-- C steps through the rows of VIEWS. Gamepad: right stick. Touch: drag on empty screen.
-- Shake, weight and hand-held life are worked out in Motion.luau. Its FEEL table holds every strength and the master switch.
local RS, UIS = game:GetService("ReplicatedStorage"), game:GetService("UserInputService")
local GuiService, me = game:GetService("GuiService"), game:GetService("Players").LocalPlayer
local S = require(RS:WaitForChild("CarKit"):WaitForChild("Config")).S
local Motion = require(script.Parent:WaitForChild("Motion"))
local ease = Motion.ease
-- One row per view. at(look): the spot in the car's model space, nil for a camera that follows from behind. shake, head: how much shake and head movement it gets.
-- A car changes a view with feel = { views = { cockpit = { fov = 58 } } } in its Config row.
local V = Vector3.new
local VIEWS = {
	{ name = "chase", shake = 1 },
	{ name = "bonnet", at = function(look) return look.hood or look.seat + V(-look.seat.X, 3.2, -3) end, fov = 62, fast = 6, tip = .02, shake = .8, head = 0 },
	{ name = "cockpit", at = function(look) return look.eye or look.seat + V(0, 3.05, -.2) end, fov = 62, fast = 6, tip = .09, shake = .6, head = 1, inside = true },
}
-- Cam.eye: set a spot in model space to sit somewhere else in the cockpit view, nil for the driver's place
local Cam = { VIEWS = VIEWS, eye = nil :: Vector3?, view = 1, orbit = 0, tilt = 0, idle = 9, zoom = 1, cursor = false }
local ray = RaycastParams.new()
ray.CollisionGroup = "WheelRay"
local function wrap(a) return (a + math.pi) % (2 * math.pi) - math.pi end
local function add(dx, dy) Cam.orbit = wrap(Cam.orbit - dx) Cam.tilt -= dy Cam.idle = 0 end

local active = false
UIS.InputChanged:Connect(function(i, used)
	if active and not used and i.UserInputType == Enum.UserInputType.MouseWheel and not VIEWS[Cam.view].at then Cam.zoom = math.clamp(Cam.zoom * (1 - i.Position.Z * .12), .7, 2.4) end
end)
UIS.TouchMoved:Connect(function(t, used) if active and not used then add(t.Delta.X * .006, t.Delta.Y * .004) end end)

function Cam.reset() Cam.yaw, Cam.slope, Cam.y, Cam.fov, Cam.pull = nil, 0, nil, nil, 0 Cam.orbit, Cam.tilt, Cam.idle = 0, 0, 9 Cam.motion, Cam.push, Cam.side, Cam.lean = Motion.new(), 0, 0, 0 end
function Cam.next() Cam.view = Cam.view % #VIEWS + 1 Cam.orbit, Cam.tilt, Cam.idle = 0, 0, 9 end
function Cam.inside() return VIEWS[Cam.view].inside == true end
function Cam.free()
	active = false
	UIS.MouseBehavior, UIS.MouseIconEnabled = Enum.MouseBehavior.Default, true
end
local c2 = {} -- what the car is doing, for Motion
local function feelCar(dt, v, out)
	local t, s = v.tyre, out and out.s
	c2.cf, c2.vel, c2.x, c2.droop = v.shown, v.root.AssemblyLinearVelocity / S, v.x, v.spec.susp.droop
	c2.rev, c2.gas, c2.gear = (s and s.rpm or t and t.rpm or 0) / v.spec.engine.redline, s and s.gas or t and t.gas or 0, s and s.gear or t and t.gear
	c2.boost, c2.rough, c2.slip = out and out.boost or 0, t and t.rough or 0, t and t.slip or 0
	c2.quiet = GuiService.ReducedMotionEnabled or me:GetAttribute("NoShake") == true
	return Motion.step(Cam.motion, dt, c2, v.look.feel and v.look.feel.shake)
end
function Cam.update(dt, v, out)
	local c = workspace.CurrentCamera
	if not v.shown then return end
	active = true
	c.CameraType = Enum.CameraType.Scriptable
	local mouse = UIS.PreferredInput == Enum.PreferredInput.KeyboardAndMouse and not Cam.cursor -- the tuning panel needs the cursor
	UIS.MouseBehavior = mouse and Enum.MouseBehavior.LockCenter or Enum.MouseBehavior.Default
	UIS.MouseIconEnabled = not mouse
	Cam.idle += dt
	if mouse then
		local d = UIS:GetMouseDelta()
		if d.Magnitude > .5 then local k = .0032 * UIS.MouseDeltaSensitivity add(d.X * k, d.Y * k * .8) end
	end
	for _, i in Cam.cursor and {} or UIS:GetGamepadState(Enum.UserInputType.Gamepad1) do
		if i.KeyCode == Enum.KeyCode.Thumbstick2 then
			local p = Vector2.new(i.Position.X, i.Position.Y)
			if p.Magnitude > .15 then add(p.X * math.abs(p.X) * 3.4 * dt, -p.Y * math.abs(p.Y) * 2 * dt) end
		end
	end

	local cf, q, look = v.shown, v.spec.camera, v.look
	local vel = v.root.AssemblyLinearVelocity / S
	local flat = Vector3.new(vel.X, 0, vel.Z)
	local speed = flat.Magnitude
	local f = cf.LookVector
	local view = VIEWS[Cam.view]
	local own = v.look.feel and v.look.feel.views and v.look.feel.views[view.name] or view
	local close = view.at ~= nil
	local F, m = Motion.FEEL, feelCar(dt, v, out)
	local g = m.g * F.weight -- right, up, forward, in g
	local zoom = q.steady and 0 or F.zoom -- a steady camera only shows what the car does
	local fast, boost = math.clamp(speed / 70, 0, 1), out and out.boost and out.boost > 0 and 1 or 0
	if close then Cam.orbit, Cam.tilt = math.clamp(Cam.orbit, -2.2, 2.2), math.clamp(Cam.tilt, -.7, .6) else Cam.tilt = math.clamp(Cam.tilt, -1.05, .2) end
	-- hands off: come back round, gently. Standing still it stays where you left it, so you can look at the car.
	if Cam.idle > 1.1 and speed > 3 then
		local k = 1 - ease(2.6 * math.min((Cam.idle - 1.1) * 1.5, 1), dt)
		Cam.orbit *= k Cam.tilt *= k
	end
	-- a slight zoom in: with speed and boost the lens opens a little while the camera closes in on the car (Cam.pull below)
	local fov = close and (own.fov or view.fov) + (own.fast or view.fast) * fast + boost * 3 or q.fov + (q.fovSpeed * .6 * fast + boost * 2.5) * zoom
	Cam.fov = Cam.fov and Cam.fov + (fov - Cam.fov) * ease(3, dt) or fov
	c.FieldOfView = Cam.fov

	if close then
		local spot = view.at(v.look)
		local h, k = view.head, own.shake or view.shake
		-- the head is thrown away from the push, and the driver leans and looks into the corner
		local yaw = -v.root.AssemblyAngularVelocity:Dot(cf.UpVector)
		Cam.lean += (math.clamp(yaw * .05 * fast ^ .5, -.07, .07) * F.weight - Cam.lean) * ease(4, dt)
		local head = V(-g.X * .022, -math.abs(g.Z) * .006, g.Z * .04) * h + m.move * k
		local at = view.inside and Cam.eye and cf * CFrame.new(Cam.eye + head * S) or cf * v.offset * CFrame.new(spot * v.k + head * S) -- Cam.eye: set by People for every seat but the driver's, in the car's own space
		c.CFrame = at * CFrame.Angles(0, Cam.orbit - Cam.lean * h, 0) * CFrame.Angles(Cam.tilt - (own.tip or view.tip) + g.Z * .016 * h + m.turn.X * k, m.turn.Y * k, m.turn.Z * k - g.X * .026 * h)
		c.Focus = cf
		return
	end

	local heading = math.atan2(-f.X, -f.Z)
	if speed > 4 and f:Dot(flat) > 0 then heading += wrap(math.atan2(-flat.X, -flat.Z) - heading) * q.slide * math.clamp((speed - 4) / 8, 0, 1) end
	Cam.yaw = Cam.yaw or heading
	Cam.yaw += wrap(heading - Cam.yaw) * ease(q.lag, dt)
	Cam.slope = (Cam.slope or 0) + (math.asin(math.clamp(f.Y, -1, 1)) * .6 - (Cam.slope or 0)) * ease(3, dt) -- lean with the hill
	-- the body moves up and down on its springs, the camera should not
	Cam.y = Cam.y and math.abs(Cam.y - cf.Y) < 12 and Cam.y + (cf.Y - Cam.y) * ease(9 + speed * .25, dt) or cf.Y
	Cam.pull += (-(fast * .5 + boost * .3) * zoom - Cam.pull) * ease(1.8, dt)
	Cam.push += ((q.steady and 0 or g.Z * (g.Z > 0 and .5 or .28)) - Cam.push) * ease(5, dt) -- the car pulls away under power and comes back at you under braking
	-- in a slide the camera is late to follow: it hangs to the outside and tips a touch
	local out_ = speed > 4 and math.clamp(-cf.RightVector:Dot(flat) / speed, -.8, .8) or 0
	Cam.side += ((out_ * .5 - g.X * .16) * F.swing * math.clamp((speed - 4) / 8, 0, 1) - Cam.side) * ease(3, dt)
	local tilt = q.steady and 0 or 1
	local target = Vector3.new(cf.X, Cam.y + .62 * S, cf.Z)
	local down = math.atan2(q.height - .55, q.distance)
	local rot = CFrame.Angles(0, Cam.yaw + Cam.orbit, 0) * CFrame.Angles(math.clamp(Cam.slope - down + Cam.tilt - g.Z * .010 * tilt, -1.35, .12), 0, 0)
	local dist = (q.distance * Cam.zoom + Cam.pull + Cam.push) * S
	local eye = target + rot * V(Cam.side * S, 0, dist)
	local hit = workspace:Raycast(target, eye - target, ray)
	if hit then eye = hit.Position + hit.Normal * .5 end
	local k, h = own.shake or view.shake, m.hand
	c.CFrame = CFrame.lookAt(eye, target + rot * V(Cam.side * .45 * S, .22 * S, 0)) * CFrame.new(m.move * (k * S)) * CFrame.Angles(h.X + m.turn.X * k, h.Y + m.turn.Y * k, h.Z + m.turn.Z * k - Cam.side * .028 * tilt)
	c.Focus = CFrame.new(target)
end
return Cam
