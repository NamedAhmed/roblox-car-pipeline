-- Cameras: chase, far chase, bonnet, cockpit. Each car sets its own distance, height, width and laziness.
local RS, UIS = game:GetService("ReplicatedStorage"), game:GetService("UserInputService")
local S = require(RS:WaitForChild("CarKit"):WaitForChild("Config")).S
local Cam = { view = 1, orbit = 0, tilt = 0, idle = 0 }
local ray = RaycastParams.new()
ray.CollisionGroup = "WheelRay"
local function wrap(a) return (a + math.pi) % (2 * math.pi) - math.pi end
function Cam.reset() Cam.yaw = nil end
function Cam.next() Cam.view = Cam.view % 4 + 1 Cam.yaw = nil end
function Cam.update(dt, v, out)
	local c = workspace.CurrentCamera
	if not v.shown then return end
	c.CameraType = Enum.CameraType.Scriptable
	local cf, q = v.shown, v.spec.camera
	local vel = v.root.AssemblyLinearVelocity / S
	local flat = Vector3.new(vel.X, 0, vel.Z)
	local speed = flat.Magnitude
	-- look around: hold right mouse, or the right stick
	local looking = UIS:IsMouseButtonPressed(Enum.UserInputType.MouseButton2)
	UIS.MouseBehavior = looking and Enum.MouseBehavior.LockCurrentPosition or Enum.MouseBehavior.Default
	if looking then
		local d = UIS:GetMouseDelta()
		Cam.orbit -= d.X * .006 Cam.tilt = math.clamp(Cam.tilt - d.Y * .004, -.3, .9) Cam.idle = 0
	else
		local stick = Vector2.zero
		for _, i in UIS:GetGamepadState(Enum.UserInputType.Gamepad1) do if i.KeyCode == Enum.KeyCode.Thumbstick2 then stick = Vector2.new(i.Position.X, i.Position.Y) end end
		if stick.Magnitude > .2 then Cam.orbit += (-stick.X * math.pi - Cam.orbit) * (1 - math.exp(-8 * dt)) Cam.idle = 0
		else Cam.idle += dt if Cam.idle > .6 then local k = math.exp(-4 * dt) Cam.orbit = wrap(Cam.orbit) * k Cam.tilt *= k end end
	end
	local f = cf.LookVector
	local heading = math.atan2(-f.X, -f.Z)
	if speed > 4 and f:Dot(flat) > 0 then heading += wrap(math.atan2(-flat.X, -flat.Z) - heading) * q.slide * math.clamp((speed - 4) / 8, 0, 1) end
	Cam.yaw = Cam.yaw or heading
	Cam.yaw += wrap(heading - Cam.yaw) * (1 - math.exp(-q.lag * dt))
	local fov = q.fov + q.fovSpeed * math.clamp(speed / 75, 0, 1) ^ 1.3 + (out and out.boost and out.boost > 0 and 6 or 0)
	Cam.fov = Cam.fov and Cam.fov + (fov - Cam.fov) * (1 - math.exp(-4 * dt)) or fov
	if Cam.view >= 3 then
		local mid = v.offset.Position.Z -- keep the eye with the body, whatever the physics centre is
		local at = Cam.view == 3 and CFrame.new(0, .72 * S, mid - 1.15 * S) or CFrame.new((v.spec.rightHand and .36 or -.36) * S, .56 * S, mid + (.3 - (v.spec.cabin or 0)) * S)
		c.CFrame = cf * at * CFrame.Angles(0, Cam.orbit, 0) * CFrame.Angles(-Cam.tilt - .03, 0, 0)
		c.FieldOfView = Cam.fov + 4
		c.Focus = cf
		return
	end
	local far = Cam.view == 2 and 1.55 or 1
	local pull = Cam.pull or 0
	local ax = v.lastVel and (vel - v.lastVel):Dot(f) / math.max(dt, .004) or 0
	v.lastVel = vel
	pull += (math.clamp(ax * .035, -.45, .6) - pull) * (1 - math.exp(-3 * dt)) -- a small push back under power, forward under braking
	Cam.pull = pull
	local dist, high = (q.distance * far + pull) * S, q.height * far * S
	local rot = CFrame.Angles(0, Cam.yaw + Cam.orbit, 0) * CFrame.Angles(-Cam.tilt, 0, 0)
	Cam.y = Cam.y and math.abs(Cam.y - cf.Y) < 20 and Cam.y + (cf.Y - Cam.y) * (1 - math.exp(-14 * dt)) or cf.Y
	local target = Vector3.new(cf.X, Cam.y + .55 * S, cf.Z)
	local eye = target + rot * Vector3.new(0, high - .55 * S, dist)
	local hit = workspace:Raycast(target, eye - target, ray)
	if hit then eye = hit.Position + hit.Normal * .6 end
	c.CFrame = CFrame.lookAt(eye, target + rot * Vector3.new(0, .25 * S, -3 * S))
	c.Focus = CFrame.new(target)
	c.FieldOfView = Cam.fov
end
return Cam
